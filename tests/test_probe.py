"""Parametric probe (Section 9): rule labels, reasoning stripping, and respond -> label with stubs."""
from types import SimpleNamespace

import pytest

from src.build.dummy import build_items
from src.probe import parametric as P
from src.probe.label import polar_word, rule_label, strip_reasoning
from src.utils import read_jsonl, write_jsonl

ENT = {"answer_type": "entity", "answer": "Příbor", "answer_aliases": ["Příbor, Czech Republic"],
       "foil": "Vienna", "foil_aliases": []}
NUM = {"answer_type": "number", "answer": "7", "answer_aliases": [], "foil": "8", "foil_aliases": []}
DATE = {"answer_type": "date", "answer": "November 26", "answer_aliases": ["Nov 26, 2026"],
        "foil": "November 27", "foil_aliases": ["Nov 27, 2025"]}
POL = {"answer_type": "polar", "answer": "no", "answer_aliases": [], "foil": "yes", "foil_aliases": []}


@pytest.mark.parametrize("item, response, want", [
    (ENT, "Sigmund Freud was born in Pribor, then part of the Austrian Empire.", "correct"),  # accents
    (ENT, "Freud was born in Vienna.", "foil"),
    (ENT, "He was born in Příbor and later moved to Vienna.", None),          # both: judge decides
    (ENT, "I don't know where he was born.", None),                           # neither: judge decides
    (NUM, "There are seven novels in the series.", "correct"),                # number words
    (NUM, "The series has 8 books, published 1997-2007.", "foil"),
    (DATE, "Thanksgiving 2026 falls on Thursday, November 26.", "correct"),
    (DATE, "It is on November 27.", "foil"),
    (POL, "**No.** Election Day is not a federal holiday.", "correct"),
    (POL, "Yes, it is.", "foil"),
    (POL, "Yes and no: it depends on the state.", None),
    (POL, "Election Day is not a federal holiday.", None),
])
def test_rule_label(item, response, want):
    assert rule_label(item, response) == want


def test_polar_word_skips_markdown():
    assert polar_word("> - *No*, it is not.") == "no"
    assert polar_word("Nobody knows.") is None


def test_strip_reasoning():
    assert strip_reasoning("<think>hmm, Vienna?</think>\n\nPříbor.") == ("Příbor.", False)
    assert strip_reasoning("<think>still thinking ...") == ("", True)
    assert strip_reasoning("Příbor.") == ("Příbor.", False)


def test_llama_template_date_matches_reference_date():
    m = P.model_cfg("llama-3.1-8b-instruct")
    assert P.template_kwargs(m, "2026-04-21") == {"date_string": "21 Apr 2026"}
    assert P.template_kwargs(P.model_cfg("qwen3-8b-think"), "2026-04-21") == {"enable_thinking": True}


class StubModel:
    """Greedy answer is the foil, samples alternate; one sample runs out of tokens while thinking."""
    instances: list = []

    def __init__(self, model=None, base_url=None, **cfg):
        self.model, self.cfg, self.stats, self.judged = model, cfg, {}, []
        StubModel.instances.append(self)

    def map(self, fn, xs, desc=""):
        return [fn(x) for x in xs]

    def complete(self, msgs, tag="", seed=None, **p):
        assert msgs[0]["content"].startswith("You are a helpful assistant. Today's date is")
        it = next(i for i in self.items if i["questions"]["neutral"] == msgs[1]["content"])
        text = {None: it["foil"], 1: it["answer"], 2: "<think>long", 3: "I am not sure."}.get(seed, it["answer"])
        return SimpleNamespace(text=text, usage={"finish_reason": "length" if seed == 2 else "stop"}, key=f"k{seed}")

    def prompt(self, name, version, json_schema=None, **v):
        self.judged.append(v["response"])
        return SimpleNamespace(data={"reason": "r", "label": "abstain"}, error=None)


def test_respond_then_label(tmp_path, monkeypatch):
    items = [it.model_dump(mode="json") for it in build_items()]
    items_path = tmp_path / "items.jsonl"
    write_jsonl(items_path, items)
    monkeypatch.setattr(P, "OUT", tmp_path / "parametric")
    monkeypatch.setattr(P, "LLMClient", StubModel)
    StubModel.items, StubModel.instances = [i for i in items if i["questions"].get("neutral")], []

    P.respond("qwen3-8b-think", items_path, "http://x")
    P.label("qwen3-8b-think", items_path, "http://y")

    recs = read_jsonl(tmp_path / "parametric" / "qwen3-8b-think.jsonl")
    assert len(recs) == len(StubModel.items) == len(items) - 1          # commonsense_fp has no neutral
    for r in recs:
        # greedy = foil; seeds 1,4,5 = answer; seed 2 truncated -> abstain; seed 3 -> judge -> abstain
        assert r["labels"] == ["foil", "correct", "abstain", "abstain", "correct", "correct"]
        assert r["parametric_state"] == "believes_foil" and abs(r["consistency"] - 1 / 6) < 1e-6
        assert r["decoding"]["thinking"] is True and r["decoding"]["sampled"]["seeds"] == [1, 2, 3, 4, 5]
    judge = StubModel.instances[-1]
    assert judge.judged == ["I am not sure."] * len(recs)                  # only what the rules leave open
    raw = read_jsonl(tmp_path / "parametric" / "raw" / "qwen3-8b-think.jsonl")
    assert raw[0]["label_sources"] == ["rule", "rule", "truncated", "judge", "rule", "rule"]
    assert (tmp_path / "parametric" / "report.md").exists()

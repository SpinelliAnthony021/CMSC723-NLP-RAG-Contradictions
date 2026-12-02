"""validate.main with a stub LLM and NLI: which items each soft check runs on, and that a soft
flag never blocks export."""
from types import SimpleNamespace

from src.build import validate as V
from src.build.dummy import build_items
from src.utils import path, read_jsonl, write_jsonl

FLAGGED = "dummy-fqa-natural_fp-0001"


class StubLLM:
    model = "stub"
    calls: list[tuple[str, str]] = []

    def map(self, fn, items, desc=""):
        return [fn(x) for x in items]

    def prompt(self, name, version, json_schema=None, **v):
        StubLLM.calls.append((name, v.get("question", "")))
        ok = {"presupposition_check": {"presuppositions": [], "presupposes_claim": True},
              "coherence_check": {"coherent": True, "problems": ""},
              "presup_answer_check": {"asks_for": "x", "answer_is_reply": False},
              "answer_specific_check": {"answer_specific": [], "has_answer_specific": False},
              "fluency_check": {"problems": "", "fluent": True}}
        if name == "true_premise_check":
            bad = v["question"] == self.flag_question
            return SimpleNamespace(data={"presuppositions": ["p"], "false_ones": ["p"] if bad else [],
                                         "all_true": not bad}, error=None)
        return SimpleNamespace(data=ok[name], error=None)


class StubNLI:
    name = "stub-nli"

    def probs(self, pairs, label="entailment"):
        return [0.99] * len(pairs)


def test_true_premise_check_runs_on_polar_items_and_only_flags(tmp_path, monkeypatch):
    monkeypatch.setenv("BUILD_RUN_DIR", str(tmp_path))
    items = [it.model_dump(mode="json") for it in build_items()]
    flagged = next(it for it in items if it["item_id"] == FLAGGED)
    StubLLM.flag_question, StubLLM.calls = flagged["questions"]["presup_true"], []
    write_jsonl(path("interim") / "generated.jsonl", items)
    monkeypatch.setattr(V, "LLMClient", StubLLM)
    monkeypatch.setattr(V, "get_nli", StubNLI)

    V.main()

    asked = [q for n, q in StubLLM.calls if n == "true_premise_check"]
    polar = [it["questions"]["presup_true"] for it in items if it["answer_type"] == "polar"]
    assert sorted(asked) == sorted(polar) and len(asked) == 2
    out = {it["item_id"]: it for it in read_jsonl(path("interim") / "validated.jsonl")}
    prov = out[FLAGGED]["provenance"]
    assert prov["auto_checks_passed"]
    assert prov["soft_flags"] == ["llm_presup_true_premise_true: takes for granted: p"]
    others = [r for iid, it in out.items() if iid != FLAGGED for r in it["provenance"]["soft_flags"]]
    assert not any(r.startswith("llm_presup_true_premise_true") for r in others)

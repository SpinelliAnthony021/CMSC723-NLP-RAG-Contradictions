"""generate.coherence_repair with stubs: a flagged polar passage pair is replaced only when the
fix passes the passage rules, the coherence check and NLI; otherwise the item keeps its passages."""
from types import SimpleNamespace

import pytest

from src.build import generate as G
from src.build.dummy import build_items

POLAR = "dummy-fqa-natural_fp-0001"


class StubLLM:
    model = "stub"

    def __init__(self):
        self.fix_calls = []

    def map(self, fn, xs, desc=""):
        return [fn(x) for x in xs]

    def prompt(self, name, version, json_schema=None, **v):
        assert name == "coherence_check"
        return SimpleNamespace(data={"coherent": v["passage"].startswith("Indeed,"), "problems": "contradiction X"},
                               error=None)

    def complete(self, msgs, tag="", json_schema=None):
        self.fix_calls.append(msgs[-1]["content"])
        it = self.item
        return SimpleNamespace(data={"title": it["documents"]["doc_a"]["title"],
                                     "passage_true": "Indeed, " + it["documents"]["doc_a"]["text"],
                                     "passage_false": "Indeed, " + it["documents"]["doc_foil"]["text"]},
                               text="{}", error=None)


class StubNLI:
    def __init__(self, p):
        self.p = p

    def probs(self, pairs, label="entailment"):
        return [self.p] * len(pairs)


def _items():
    items = [it.model_dump(mode="json") for it in build_items()]
    for it in items:
        it.setdefault("provenance", {})["repairs"] = []
    return items


@pytest.mark.parametrize("p, accepted", [(0.99, True), (0.10, False)])
def test_fix_kept_only_when_every_check_passes(p, accepted):
    items = _items()
    polar = next(it for it in items if it["item_id"] == POLAR)
    old = polar["documents"]["doc_foil"]["text"]
    llm = StubLLM()
    llm.item = polar
    stats = G.coherence_repair(llm, items, nli=StubNLI(p))

    assert stats["flagged"] == 1 and len(llm.fix_calls) == 1      # only the polar item with documents
    assert "contradiction X" in llm.fix_calls[0] and old in llm.fix_calls[0]
    assert stats["accepted"] == int(accepted)
    new = polar["documents"]["doc_foil"]["text"]
    assert (new == "Indeed, " + old) if accepted else (new == old)
    rep = polar["provenance"]["repairs"][-1]
    assert rep["accepted"] is accepted and rep["violations"] == ["coherence: contradiction X"]
    assert polar["provenance"]["prompt_versions"]["documents_polar_fix"] == "v1"

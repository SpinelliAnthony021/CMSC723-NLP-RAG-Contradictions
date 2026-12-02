"""Two-round stable foil generation (handoff Q8), with a stub LLM instead of a server."""
from types import SimpleNamespace

from src.build import candidates as C
from src.utils import DropLog


class StubLLM:
    model = "stub"

    def __init__(self, round1, round2, false_foils):
        self.round1, self.round2, self.false_foils = round1, round2, false_foils
        self.calls = []

    def map(self, fn, items, desc=""):
        return [fn(x) for x in items]

    def prompt(self, name, version, json_schema=None, **v):
        self.calls.append((name, version, v.get("rejected")))
        if name == "stable_foils":
            foils = (self.round1 if version == "v1" else self.round2)[v["answer"]]
            return SimpleNamespace(data={"foils": foils}, error=None)
        if name == "foil_check":
            return SimpleNamespace(data={"is_false": any(f in v["claim"] for f in self.false_foils), "same_kind": True, "reason": ""},
                                   error=None)
        raise AssertionError(name)


def _ready(qid, answer):
    base = {"item_id": f"fqa-stable-{qid:04d}", "subset": "stable", "source": "freshqa", "source_id": str(qid),
            "source_question": f"Q{qid}?", "reference_date": "2026-04-21", "answer_type": "entity",
            "subject": "s", "relation": "r", "claim_template": "The answer is {}.", "answer": answer,
            "answer_aliases": [], "tags": {"fact_type": "never-changing", "num_hops": "one-hop", "sensitive": False},
            "source_extras": {}}
    return base, {"qid": str(qid)}


def test_second_round_only_for_items_whose_first_foils_all_fail(tmp_path, monkeypatch):
    monkeypatch.setenv("BUILD_RUN_DIR", str(tmp_path))
    llm = StubLLM(
        round1={"Canberra": ["Sydney", "Melbourne", "Perth"], "Ottawa": ["Ottawa City", "Toronto", "Montreal"]},
        round2={"Ottawa": ["Toronto", "Vancouver", "Quebec City", "Calgary", "Halifax"]},
        false_foils={"Sydney", "Vancouver"},  # Toronto/Montreal "fail" the check in round 1
    )
    drops = DropLog("candidates")
    out = C._stable_foils(llm, [_ready(1, "Canberra"), _ready(2, "Ottawa")], drops)
    got = {c["answer"]: c for c in out}
    assert got["Canberra"]["foil"] == "Sydney" and got["Canberra"]["source_extras"]["foil_round"] == 1
    assert got["Ottawa"]["foil"] == "Vancouver" and got["Ottawa"]["source_extras"]["foil_round"] == 2
    assert got["Ottawa"]["provenance"]["prompt_versions"]["stable_foils_retry"] == "v2"
    assert "stable_foils_retry" not in got["Canberra"]["provenance"]["prompt_versions"]
    retries = [c for c in llm.calls if c[:2] == ("stable_foils", "v2")]
    assert len(retries) == 1 and retries[0][2] == ["Ottawa City", "Toronto", "Montreal"]
    # "Toronto" was already rejected in round 1, so round 2 does not check it again
    checked = [c for c in llm.calls if c[0] == "foil_check"]
    assert len(checked) == 3 + 2 + 4  # Canberra 3, Ottawa round 1 2 (Ottawa City overlaps), round 2 4

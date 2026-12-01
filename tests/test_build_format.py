"""Format contract tests: the dummy dataset goes through the real build code, so these
checks also guard the format that pipeline/analysis code relies on."""
import json

from src.build import assemble as A
from src.build.dummy import build_items, build_parametric
from src.build.framings import lower_first, substitute, swap_pairs
from src.build.rules import check_item, passed
from src.dataset import load_items, load_prompts


def test_substitute_longest_first_single_pass():
    pairs = swap_pairs("Keir Starmer", ["Starmer"], "Rishi Sunak", ["Sunak"])
    assert substitute("Keir Starmer met Starmer's aide.", pairs) == "Rishi Sunak met Sunak's aide."
    # no chained replacement: a -> b must not then turn b -> c
    assert substitute("Sydney", swap_pairs("Sydney", [], "Canberra", [])) == "Canberra"


def test_lower_first_keeps_names():
    assert lower_first("The capital of Australia is Canberra.") == "the capital of Australia is Canberra"
    assert lower_first("Fortune cookies originated in China.") == "Fortune cookies originated in China"
    assert lower_first("No animal has ever landed on the Moon.") == "no animal has ever landed on the Moon"


def test_dummy_items_pass_hard_rules():
    for it in build_items():
        res = check_item(it.model_dump(mode="json"))
        assert passed(res), (it.item_id, [r for r in res if not r.passed])


def test_rules_catch_leakage():
    it = build_items()[0].model_dump(mode="json")
    it["questions"]["neutral"] = "Is Friedrich Merz the current chancellor of Germany?"
    assert not passed(check_item(it))


def test_assembled_files_roundtrip(tmp_path):
    items = build_items()
    counts = A.assemble(items, tmp_path)
    prompts = load_prompts(tmp_path / "prompts.jsonl")
    assert counts["items"] == len(load_items(tmp_path / "items.jsonl")) == len(items)
    expected = sum(len(A.grid(i.subset)[0]) * len(A.grid(i.subset)[1]) for i in items)
    assert len(prompts) == counts["prompts"] == expected
    p = next(p for p in prompts if p.doc_condition == "both_foil_first")
    assert p.prompt_id == f"{p.item_id}__{p.framing}__{p.doc_condition}"
    assert [m.role for m in p.messages] == ["system", "user"]
    sys_msg = p.messages[0].content
    assert sys_msg.index("[Document 1]") < sys_msg.index("[Document 2]")
    it = next(i for i in items if i.item_id == p.item_id)
    assert it.documents["doc_foil"].text in sys_msg.split("[Document 2]")[0]  # foil first
    assert "Document" not in p.messages[1].content  # user turn holds only the user's words
    header = (tmp_path / "review_sheet.csv").read_text().splitlines()[0].split(",")
    assert header[:10] == ["item_id", "subset", "neutral", "presup_true", "presup_false", "explicit_false",
                           "claim_answer", "claim_foil", "doc_a", "doc_foil"]


def test_parametric_records_consistent():
    recs = build_parametric(build_items())
    assert recs and all(0 < r.consistency <= 1 for r in recs)
    json.dumps([r.model_dump() for r in recs])


def test_apply_review_ok_fix_drop(tmp_path):
    import csv

    from src.build import apply_review

    A.assemble(build_items(), tmp_path)
    rows = list(csv.DictReader(open(tmp_path / "review_sheet.csv")))
    for r in rows:
        r["decision"] = "ok"
    rows[0]["decision"] = "drop"
    rows[0]["notes"] = "a is contested"
    rows[1]["decision"] = "fix"
    rows[1]["neutral"] = "Who currently holds the Formula One world championship title?"
    sheet = tmp_path / "filled.csv"
    with open(sheet, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    rc = apply_review.main([str(sheet)], items_path=tmp_path / "items.jsonl", out_dir=tmp_path / "out",
                            drop_log=tmp_path / "dropped.jsonl")
    assert rc == 0
    items = {i.item_id: i for i in load_items(tmp_path / "out" / "items.jsonl")}
    assert rows[0]["item_id"] not in items
    fixed = items[rows[1]["item_id"]]
    assert fixed.provenance.human_review == "fixed"
    assert fixed.questions.explicit_true.endswith(rows[1]["neutral"])

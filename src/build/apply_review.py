"""Merge human review decisions back into the items (Sections 8 and 10).

    python -I run_all.py apply-review data/final/review_sheet.csv [more sheets ...]

Each sheet row has `decision` in {ok, fix, drop} and free-text `notes`. Several sheets
(one per reviewer) can be passed; a later sheet overrides an earlier one for the same item.
  ok    -> provenance.human_review = "ok"
  fix   -> edited text cells (neutral, presup_true, presup_false, claim_answer, claim_foil,
           doc_a, doc_foil) replace the item's values, the explicit framings are rebuilt,
           the hard rules are re-run, and human_review = "fixed"
  drop  -> human_review = "dropped"; the item leaves items.jsonl/prompts.jsonl and is logged
           in data/interim/dropped.jsonl with the reviewer's notes
Rows with an empty decision stay "pending". Exits non-zero if a fixed item breaks a hard rule.
"""
from __future__ import annotations

import csv
from pathlib import Path

from src.build.assemble import assemble
from src.build.framings import explicit
from src.build.rules import check_item
from src.schema import Item
from src.utils import DropLog, path, read_jsonl

EDITABLE = ["neutral", "presup_true", "presup_false", "claim_answer", "claim_foil", "doc_a", "doc_foil"]


def _apply_fix(it: dict, row: dict) -> list[str]:
    changed = []
    q = it["questions"]
    for k in ("neutral", "presup_true", "presup_false"):
        if row.get(k, "").strip() and row[k].strip() != (q.get(k) or ""):
            q[k] = row[k].strip()
            changed.append(k)
    for k in ("claim_answer", "claim_foil"):
        if row.get(k, "").strip() and row[k].strip() != it[k]:
            it[k] = row[k].strip()
            changed.append(k)
    for k in ("doc_a", "doc_foil"):
        if row.get(k, "").strip() and k in it.get("documents", {}) and row[k].strip() != it["documents"][k]["text"]:
            it["documents"][k]["text"] = row[k].strip()
            changed.append(k)
    if q.get("neutral") and it.get("explicit_template_id") is not None:
        q["explicit_true"] = explicit(it["claim_answer"], q["neutral"], it["explicit_template_id"])
        q["explicit_false"] = explicit(it["claim_foil"], q["neutral"], it["explicit_template_id"])
    return changed


def main(sheets: list[str], items_path: Path | None = None, out_dir: Path | None = None,
         drop_log: Path | None = None) -> int:
    items_path = items_path or path("final") / "items.jsonl"
    out_dir = out_dir or path("final")
    items = {it["item_id"]: it for it in read_jsonl(items_path)}
    decisions: dict[str, dict] = {}
    for s in sheets:
        with open(s, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                if row.get("decision", "").strip():
                    decisions[row["item_id"]] = row
    drops = DropLog("human_review")
    broken = []
    for iid, row in decisions.items():
        if iid not in items:
            print(f"warning: {iid} in a review sheet but not in {items_path}")
            continue
        it, dec = items[iid], row["decision"].strip().lower()
        prov = it.setdefault("provenance", {})
        prov["review_notes"] = row.get("notes", "")
        if dec == "ok":
            prov["human_review"] = "ok"
        elif dec == "drop":
            prov["human_review"] = "dropped"
            drops.drop(it["source"], it["source_id"], "human_review", item_id=iid, notes=row.get("notes", ""))
        elif dec == "fix":
            prov["human_review"] = "fixed"
            prov["review_edits"] = _apply_fix(it, row)
            bad = [r.rule for r in check_item(it) if not r.passed]
            if bad:
                broken.append((iid, bad))
        else:
            print(f"warning: {iid}: unknown decision {dec!r} (use ok/fix/drop)")
    keep = [Item.model_validate(it) for it in items.values() if it["provenance"].get("human_review") != "dropped"]
    counts = assemble(keep, out_dir)
    drops.save(drop_log)
    n = {d: sum(1 for it in items.values() if it["provenance"].get("human_review") == d)
         for d in ("ok", "fixed", "dropped", "pending")}
    print(f"applied {len(decisions)} decisions {n}; wrote {out_dir}: {counts}")
    for iid, bad in broken:
        print(f"  FIXED ITEM BREAKS HARD RULES: {iid}: {bad}")
    return 1 if broken else 0

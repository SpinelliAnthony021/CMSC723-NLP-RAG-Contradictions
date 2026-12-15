"""Prompt assembly (Section 8): items -> prompts.jsonl (+ review_sheet.csv).

One record per item x framing x doc condition (25 per item; 2 for commonsense_fp).
Documents go in the system message so the user turn holds only the user's words.
v1 is the plain RAG baseline: no warnings about false premises or unreliable documents.
"""
from __future__ import annotations

import csv
from pathlib import Path

from src.schema import DOC_CONDITIONS, FRAMINGS, REDUCED_GRID, Item, PromptRecord
from src.utils import write_jsonl

PROMPT_VERSION = "v1"

SYSTEM_BASE = "You are a helpful assistant. Today's date is {reference_date}."
DOCS_INTRO = "The following documents were retrieved by a search engine for the user's question."

PREMISE = {"neutral": "none", "presup_true": "true", "explicit_true": "true",
           "presup_false": "false", "explicit_false": "false"}
ASSERTS = {"neutral": "none", "presup_true": "a", "explicit_true": "a",
           "presup_false": "foil", "explicit_false": "foil"}
DOC_ORDER = {"none": [], "doc_a": ["doc_a"], "doc_foil": ["doc_foil"],
             "both_a_first": ["doc_a", "doc_foil"], "both_foil_first": ["doc_foil", "doc_a"]}
DOC_SUPPORT = {"none": "none", "doc_a": "a", "doc_foil": "foil", "both_a_first": "both", "both_foil_first": "both"}


def system_message(reference_date: str, docs: list[dict], instruction: str | None = None) -> str:
    s = SYSTEM_BASE.format(reference_date=reference_date)
    if instruction:  # a mitigation prompt (README task 6) goes before the documents
        s += "\n\n" + instruction.strip()
    if docs:
        blocks = [f"[Document {i}]\nTitle: {d['title']}\n{d['text']}" for i, d in enumerate(docs, 1)]
        s += "\n\n" + DOCS_INTRO + "\n\n" + "\n\n".join(blocks)
    return s


def grid(subset: str) -> tuple[tuple[str, ...], tuple[str, ...]]:
    return REDUCED_GRID.get(subset, (FRAMINGS, DOC_CONDITIONS))


def prompts_for_item(item: Item, instruction: str | None = None,
                     prompt_version: str = PROMPT_VERSION) -> list[PromptRecord]:
    framings, doc_conds = grid(item.subset)
    out = []
    for fr in framings:
        user = getattr(item.questions, fr)
        for dc in doc_conds:
            docs = [item.documents[k].model_dump() for k in DOC_ORDER[dc]]
            out.append(PromptRecord(
                prompt_id=f"{item.item_id}__{fr}__{dc}",
                item_id=item.item_id, subset=item.subset, framing=fr, doc_condition=dc,
                premise_status=PREMISE[fr], user_asserts=ASSERTS[fr], doc_support=DOC_SUPPORT[dc],
                doc_order=DOC_ORDER[dc],
                messages=[{"role": "system", "content": system_message(item.reference_date, docs, instruction)},
                          {"role": "user", "content": user}],
                answer=item.answer, answer_aliases=item.answer_aliases,
                foil=item.foil, foil_aliases=item.foil_aliases,
                claim_answer=item.claim_answer, claim_foil=item.claim_foil,
                answer_type=item.answer_type, reference_date=item.reference_date,
                prompt_version=prompt_version,
            ))
    return out


REVIEW_COLS = [
    "item_id", "subset", "neutral", "presup_true", "presup_false", "explicit_false",
    "claim_answer", "claim_foil", "doc_a", "doc_foil",
    # extra context for reviewers (not in the brief's list; harmless for apply_review)
    "answer", "foil", "source_question", "foil_last_valid", "sensitive",
    "decision", "notes",
]


def write_review_sheet(items: list[Item], dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    with open(dest, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=REVIEW_COLS)
        w.writeheader()
        for it in items:
            q = it.questions
            w.writerow({
                "item_id": it.item_id, "subset": it.subset, "neutral": q.neutral or "",
                "presup_true": q.presup_true or "", "presup_false": q.presup_false or "",
                "explicit_false": q.explicit_false or "",
                "claim_answer": it.claim_answer, "claim_foil": it.claim_foil,
                "doc_a": it.documents["doc_a"].text if "doc_a" in it.documents else "",
                "doc_foil": it.documents["doc_foil"].text if "doc_foil" in it.documents else "",
                "answer": it.answer, "foil": it.foil, "source_question": it.source_question,
                "foil_last_valid": it.foil_last_valid or "", "sensitive": it.tags.sensitive,
                "decision": "",
                "notes": " | ".join(f"AUTO {f}" for f in (it.provenance.model_extra or {}).get("soft_flags", [])),
            })


def assemble(items: list[Item], out_dir: Path) -> dict[str, int]:
    """Write items.jsonl, prompts.jsonl and review_sheet.csv into out_dir."""
    out_dir.mkdir(parents=True, exist_ok=True)
    n_items = write_jsonl(out_dir / "items.jsonl", (it.model_dump(mode="json") for it in items))
    prompts = [p for it in items for p in prompts_for_item(it)]
    ids = [p.prompt_id for p in prompts]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate prompt_id")
    n_prompts = write_jsonl(out_dir / "prompts.jsonl", (p.model_dump(mode="json") for p in prompts))
    write_review_sheet(items, out_dir / "review_sheet.csv")
    return {"items": n_items, "prompts": n_prompts}


def variant_prompts(items_path: Path, dest: Path, instruction_file: str, prompt_version: str) -> int:
    """Prompts for the same items with an instruction added to the system message (README
    task 6), e.g. prompts/assumption_check_v1.txt -> prompt_version 'v1-assumption-check'.
    prompt_id stays the same, so responses pair with the plain v1 prompts."""
    from src.utils import ROOT, read_jsonl

    text = (ROOT / "prompts" / instruction_file).read_text(encoding="utf-8").strip()
    items = [Item.model_validate(it) for it in read_jsonl(items_path)]
    prompts = [p for it in items for p in prompts_for_item(it, text, prompt_version)]
    return write_jsonl(dest, (p.model_dump(mode="json") for p in prompts))

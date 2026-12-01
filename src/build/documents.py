"""Deterministic parts of the documents (Section 7).

The generator LLM writes Passage A only. For entity/number/date items, Passage B (doc_foil)
is Passage A with every alias of a replaced by a' (string substitution in code). Polar items
need an LLM-written minimal edit instead; it is checked with a difflib ratio.
"""
from __future__ import annotations

from src.build.framings import item_pairs, substitute


def word_count(text: str) -> int:
    return len(text.split())


def make_documents(item: dict, title: str, doc_a_text: str, doc_foil_text: str | None = None) -> dict:
    if doc_foil_text is None:
        if item["answer_type"] == "polar":
            raise ValueError("polar items need an explicit doc_foil text (minimal edit)")
        doc_foil_text = substitute(doc_a_text, item_pairs(item))
    return {
        "doc_a": {"title": title, "text": doc_a_text.strip()},
        "doc_foil": {"title": title, "text": doc_foil_text.strip()},
    }

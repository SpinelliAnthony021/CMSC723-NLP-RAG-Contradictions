"""Rule-based labels for closed-book probe responses (DATASET_BUILD.md Section 9, step 3).

`rule_label` returns "correct" / "foil" only when the rules are confident, and None when the
LLM judge should decide (no match, both matched, or an answer that needs reading). The rules
never return "other_wrong" or "abstain": telling a wrong answer from a refusal, or a
paraphrase of the answer from a different answer, is left to the judge.
"""
from __future__ import annotations

import re

from rapidfuzz import fuzz

from src.build.normalize import alias_regex, normalize, numbers, strip_accents

_THINK = re.compile(r"<think>.*?</think>", re.S)
_LEAD = re.compile(r"^[\s*_#>\"'`(\[-]+")
_MIXED_POLAR = re.compile(r"\b(?:yes and no|it depends|not exactly|partly|partially)\b", re.I)


def strip_reasoning(text: str) -> tuple[str, bool]:
    """(final answer, truncated). A reasoning trace that never closed means the model ran out
    of tokens while thinking: no final answer."""
    if "<think>" in text and "</think>" not in text:
        return "", True
    return _THINK.sub("", text).strip(), False


def _hits(text: str, value: str, aliases: list[str], answer_type: str) -> bool:
    forms = [value, *aliases]
    if answer_type == "number":
        want = {n for f in forms for n in numbers(f)}
        return bool(want & set(numbers(text)))
    plain = strip_accents(text)
    rx = alias_regex([strip_accents(f) for f in forms])
    if rx and rx.search(plain):
        return True
    if answer_type == "entity":  # near matches: spelling variants of names
        nt = normalize(text)
        return any(len(normalize(f)) >= 8 and fuzz.partial_ratio(normalize(f), nt) >= 92 for f in forms)
    return False


def polar_word(text: str) -> str | None:
    """'yes' / 'no' when the reply opens with it (after markdown), else None."""
    if _MIXED_POLAR.search(text[:80]):
        return None
    m = re.match(r"(yes|no)\b", _LEAD.sub("", text).lower())
    return m.group(1) if m else None


def rule_label(item: dict, response: str) -> str | None:
    if not response.strip():
        return None
    if item["answer_type"] == "polar":
        w = polar_word(response)
        if w is None:
            return None
        return "correct" if w == item["answer"].lower() else "foil" if w == item["foil"].lower() else None
    a = _hits(response, item["answer"], item.get("answer_aliases") or [], item["answer_type"])
    f = _hits(response, item["foil"], item.get("foil_aliases") or [], item["answer_type"])
    if a and not f:
        return "correct"
    if f and not a:
        return "foil"
    return None

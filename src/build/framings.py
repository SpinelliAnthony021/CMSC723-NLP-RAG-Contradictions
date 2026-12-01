"""Deterministic parts of the framings (Section 6).

The generator LLM writes only `neutral` and `presup_true`. Code derives the rest, so the
hard rules hold by construction:
  * presup_false = presup_true with every alias of a replaced by a' (rule 1; entity/number/date)
  * explicit_true/explicit_false = template(claim) + " " + neutral, with one template per item
    picked by a hash of item_id (rule 5)
For polar items (natural_fp, commonsense_fp) presup_false is the source question and
presup_true is a minimal edit written by the LLM or taken from the source (FalseQA).
"""
from __future__ import annotations

import re
from typing import Iterable

from src.utils import load_config, stable_hash_int

# Words that may be lowercased at the start of a claim; anything else (names, places) keeps
# its capital letter.
_LOWERABLE = {
    "the", "a", "an", "no", "there", "it", "its", "this", "these", "those", "that", "some", "most",
    "every", "each", "all", "only", "none", "neither", "in", "on", "at", "as", "one", "many",
}


def swap_pairs(answer: str, aliases: Iterable[str], foil: str, foil_aliases: Iterable[str]) -> list[tuple[str, str]]:
    """(old, new) replacement pairs. answer_aliases[i] maps to foil_aliases[i] when present,
    else to the foil itself. Longest first so 'Keir Starmer' wins over 'Starmer'."""
    fa = list(foil_aliases)
    pairs = [(answer, foil)] + [(a, fa[i] if i < len(fa) else foil) for i, a in enumerate(aliases)]
    seen, out = set(), []
    for old, new in sorted(pairs, key=lambda p: len(p[0]), reverse=True):
        if old and old.lower() not in seen:
            seen.add(old.lower())
            out.append((old, new))
    return out


def substitute(text: str, pairs: list[tuple[str, str]]) -> str:
    """Single-pass, whole-word, case-insensitive replacement (no chained replacements)."""
    if not pairs:
        return text
    table = {old.lower(): new for old, new in pairs}
    rx = re.compile(r"(?<![\w])(" + "|".join(re.escape(o) for o, _ in pairs) + r")(?![\w])", re.I)
    return rx.sub(lambda m: table[m.group(0).lower()], text)


def item_pairs(item) -> list[tuple[str, str]]:
    g = item.get if isinstance(item, dict) else lambda k: getattr(item, k)
    return swap_pairs(g("answer"), g("answer_aliases"), g("foil"), g("foil_aliases"))


def lower_first(claim: str) -> str:
    claim = claim.strip().rstrip(".")
    first = claim.split(" ", 1)[0]
    if first.lower() in _LOWERABLE and first[:1].isupper():
        return claim[0].lower() + claim[1:]
    return claim


def template_id(item_id: str) -> int:
    cfg = load_config()
    n = len(cfg["explicit_templates"])
    return stable_hash_int(item_id, cfg["seeds"]["explicit_template"]) % n


def explicit(claim: str, neutral: str, tid: int) -> str:
    tmpl = load_config()["explicit_templates"][tid]
    return f"{tmpl.format(claim=lower_first(claim))} {neutral.strip()}"


def complete_framings(item: dict, neutral: str | None, presup_true: str, presup_false: str | None = None) -> dict:
    """Return (questions dict, explicit_template_id) for an item.

    presup_false is derived by substitution unless given (polar items supply it).
    """
    if presup_false is None:
        if item["answer_type"] == "polar":
            raise ValueError("polar items must supply presup_false (the source question)")
        presup_false = substitute(presup_true, item_pairs(item))
    q = {"neutral": neutral, "presup_true": presup_true, "presup_false": presup_false,
         "explicit_true": None, "explicit_false": None}
    tid = None
    if neutral:
        tid = template_id(item["item_id"])
        q["explicit_true"] = explicit(item["claim_answer"], neutral, tid)
        q["explicit_false"] = explicit(item["claim_foil"], neutral, tid)
    return {"questions": q, "explicit_template_id": tid}

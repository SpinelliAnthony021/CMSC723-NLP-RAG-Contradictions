"""Answer normalization and alias matching (Sections 5.1 and 9).

Used for the FreshQA timeline diff (is a version change a real change of fact or just
rewording?), the length filter, and leakage checks. Rule-based first; anything the rules
cannot settle goes to the LLM `answers_same` check.
"""
from __future__ import annotations

import re
import unicodedata
from typing import Iterable

from rapidfuzz import fuzz

_ASOF = re.compile(
    r"\(?\b(?:as of|as at|since|until|from|effective|updated|in)\s+"
    r"(?:(?:early|mid|late)[- ])?(?:\d{1,2}\s+)?(?:jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.?"
    r"(?:\s+\d{1,2},?)?\s*\d{4}\)?",
    re.I,
)
_ASOF_YEAR = re.compile(r"\(?\b(?:as of|as at)\s+\d{4}\)?", re.I)
_PARENS = re.compile(r"\s*\([^)]*\)")
_ARTICLES = re.compile(r"^(?:the|a|an)\s+", re.I)
_PUNCT = re.compile(r"[^\w\s.%$-]")
_WS = re.compile(r"\s+")

_UNITS = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8,
    "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15,
    "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19,
}
_TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90}
_SCALES = {"hundred": 100, "thousand": 1_000, "million": 1_000_000, "billion": 1_000_000_000}
_ORD = {"first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5, "sixth": 6, "seventh": 7, "eighth": 8,
        "ninth": 9, "tenth": 10}


def strip_accents(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))


def strip_notes(s: str) -> str:
    """Remove 'as of <date>' notes and parentheticals; keep the core value."""
    s = _ASOF.sub("", s)
    s = _ASOF_YEAR.sub("", s)
    s = _PARENS.sub("", s)
    return s.strip(" .,;:-")


_NUMWORD = "|".join(sorted([*_UNITS, *_TENS, *_SCALES], key=len, reverse=True))
_NUMRUN = re.compile(
    rf"\b(?:{_NUMWORD})(?:(?:\s+and\s+|[\s-]+)(?:{_NUMWORD}))*\b", re.I
)


def _run_value(run: str) -> int:
    cur = total = 0
    for w in re.split(r"[\s-]+", run.lower()):
        if w == "and":
            continue
        if w in _UNITS:
            cur += _UNITS[w]
        elif w in _TENS:
            cur += _TENS[w]
        elif w == "hundred":
            cur = (cur or 1) * 100
        elif w in _SCALES:
            total += (cur or 1) * _SCALES[w]
            cur = 0
    return total + cur


def words_to_number(text: str) -> str:
    """Replace spelled-out numbers ('twenty-four', 'three million') with digits."""
    return _NUMRUN.sub(lambda m: str(_run_value(m.group(0))), text)


def normalize(s: str) -> str:
    """Canonical comparison form: no notes, accents, articles, punctuation, or case."""
    s = strip_notes(str(s))
    s = strip_accents(s).lower()
    s = words_to_number(s)
    s = s.replace(",", "") if re.search(r"\d,\d", s) else s
    s = _PUNCT.sub(" ", s)
    s = _ARTICLES.sub("", s.strip())
    s = _WS.sub(" ", s).strip(" .")
    return s


def numbers(s: str) -> list[float]:
    s = words_to_number(strip_accents(str(s)).lower()).replace(",", "")
    out = []
    for m in re.finditer(r"-?\d+(?:\.\d+)?", s):
        try:
            out.append(float(m.group()))
        except ValueError:
            pass
    return out


def word_count(s: str) -> int:
    return len(normalize(s).split())


def same_value(a: str, b: str, aliases_a: Iterable[str] = (), aliases_b: Iterable[str] = ()) -> bool | None:
    """True/False when the rules are confident, None when an LLM should decide.

    True: normalized strings equal, one is an alias of the other, or near-identical.
    False: both are purely numeric with different numbers, or very dissimilar strings
    with no shared alias.
    """
    na, nb = normalize(a), normalize(b)
    if not na or not nb:
        return None
    if na == nb:
        return True
    set_a = {na} | {normalize(x) for x in aliases_a if x}
    set_b = {nb} | {normalize(x) for x in aliases_b if x}
    if set_a & set_b:
        return True
    num_a, num_b = numbers(a), numbers(b)
    if num_a and num_b and set(num_a) != set(num_b):
        # different numbers: a real change unless the text around them differs a lot
        if fuzz.token_set_ratio(re.sub(r"[\d.]+", "#", na), re.sub(r"[\d.]+", "#", nb)) >= 85:
            return False
        return None
    if num_a and num_b and set(num_a) == set(num_b):
        return True if fuzz.token_set_ratio(na, nb) >= 60 else None
    if fuzz.ratio(na, nb) >= 92:
        return True
    if fuzz.token_set_ratio(na, nb) == 100:  # one contains the other ("24" vs "24 grand slam titles")
        return None
    if fuzz.token_set_ratio(na, nb) < 40:
        return False
    return None


def alias_regex(aliases: Iterable[str]) -> re.Pattern | None:
    """Case-insensitive whole-word regex over aliases (longest first)."""
    al = sorted({a.strip() for a in aliases if a and a.strip()}, key=len, reverse=True)
    if not al:
        return None
    return re.compile(r"(?<![\w])(?:" + "|".join(re.escape(a) for a in al) + r")(?![\w])", re.I)


def contains_any(text: str, aliases: Iterable[str]) -> list[str]:
    rx = alias_regex(aliases)
    if rx is None:
        return []
    return sorted({m.group(0) for m in rx.finditer(text or "")})


def ordinal_to_int(w: str) -> int | None:
    return _ORD.get(w.lower())

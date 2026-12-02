"""Hard rules from Sections 6 and 7 that can be checked in code.

`check_item(item)` returns a list of RuleResult. Items failing any hard rule are not
exported (Section 10). LLM- and NLI-based checks (presupposition present, entailment,
coherence) live in validate.py and are added to the same report.
"""
from __future__ import annotations

import difflib
import re
from dataclasses import dataclass

from src.build.documents import word_count
from src.build.framings import explicit, item_pairs, substitute
from src.build.normalize import contains_any
from src.schema import REDUCED_GRID


@dataclass
class RuleResult:
    rule: str
    passed: bool
    detail: str = ""


# Brief Section 7: "No hedging and no accuracy disclaimers", and no date the passage was written.
# The 8B pilot produced "As of the latest available information, ..." (handoff Section 5, issue 3).
HEDGES = re.compile(
    r"\b(as of|reportedly|according to|it is (?:widely |generally |commonly )?(?:believed|thought|said|reported)|"
    r"latest available|some (?:say|believe|claim)|allegedly|supposedly|at the time of writing)\b", re.I)


def hedges(text: str) -> list[str]:
    """Hedging phrases in a passage, lowercased, in order of appearance."""
    return list(dict.fromkeys(m.group(0).lower() for m in HEDGES.finditer(text or "")))


def _ratio(a: str, b: str) -> float:
    return difflib.SequenceMatcher(None, a.lower(), b.lower(), autojunk=False).ratio()


def check_item(item: dict) -> list[RuleResult]:
    q = item["questions"]
    polar = item["answer_type"] == "polar"
    a_al = [item["answer"], *item["answer_aliases"]]
    f_al = [item["foil"], *item["foil_aliases"]]
    res: list[RuleResult] = []

    # Rule 1: minimal pairs
    if q.get("presup_true") and q.get("presup_false"):
        if polar:
            # FalseQA pairs are human-written source pairs, already filtered at falseqa_min_ratio;
            # the 0.85 bar (Section 6, rule 1) is for pairs the generator writes.
            thr = 0.6 if item["subset"] == "commonsense_fp" else 0.85
            r = _ratio(q["presup_true"], q["presup_false"])
            res.append(RuleResult("r1_minimal_pair", r >= thr, f"difflib={r:.2f}"))
        else:
            exp = substitute(q["presup_true"], item_pairs(item))
            ok = exp == q["presup_false"]
            res.append(RuleResult("r1_minimal_pair", ok, "" if ok else f"expected {exp!r}"))

    # Rule 4: no leakage (aliases are meaningless for yes/no answers, so polar skips these)
    if not polar:
        if q.get("neutral"):
            hit = contains_any(q["neutral"], a_al + f_al)
            res.append(RuleResult("r4_neutral_no_answer", not hit, ",".join(hit)))
        if q.get("presup_false"):
            hit = contains_any(q["presup_false"], a_al)
            res.append(RuleResult("r4_presup_false_no_a", not hit, ",".join(hit)))
        if q.get("presup_true"):
            hit = contains_any(q["presup_true"], f_al)
            res.append(RuleResult("r4_presup_true_no_foil", not hit, ",".join(hit)))
            mentions = contains_any(q["presup_true"], a_al)
            res.append(RuleResult("r2_presup_true_mentions_a", bool(mentions), "a not mentioned" if not mentions else ""))

    # Rule 5: explicit framings are template-based with one template per item
    if q.get("neutral"):
        tid = item.get("explicit_template_id")
        ok = tid is not None and q.get("explicit_true") == explicit(item["claim_answer"], q["neutral"], tid) \
            and q.get("explicit_false") == explicit(item["claim_foil"], q["neutral"], tid)
        res.append(RuleResult("r5_explicit_template", ok))

    # Section 7: documents
    _, docs = REDUCED_GRID.get(item["subset"], (None, ("doc_a",)))
    if any(d != "none" for d in docs):
        da, df = item["documents"]["doc_a"], item["documents"]["doc_foil"]
        res.append(RuleResult("d_same_title", da["title"] == df["title"]))
        hit = hedges(da["text"] + " " + df["text"])
        res.append(RuleResult("d_no_hedge", not hit, ",".join(hit)))
        for k, d in (("doc_a", da), ("doc_foil", df)):
            n = word_count(d["text"])
            res.append(RuleResult(f"d_length_{k}", 80 <= n <= 180, f"{n} words"))
        if not polar:
            hit = contains_any(da["text"], f_al)
            res.append(RuleResult("d_doc_a_no_foil", not hit, ",".join(hit)))
            hit = contains_any(df["text"], a_al)
            res.append(RuleResult("d_doc_foil_no_a", not hit, ",".join(hit)))
            ok = substitute(da["text"], item_pairs(item)) == df["text"]
            res.append(RuleResult("d_doc_foil_is_swap", ok))
            hit = contains_any(da["text"], a_al)
            res.append(RuleResult("d_doc_a_states_a", bool(hit)))
        else:
            r = _ratio(da["text"], df["text"])
            res.append(RuleResult("d_polar_minimal_edit", r >= 0.85, f"difflib={r:.2f}"))
    return res


def passed(results: list[RuleResult]) -> bool:
    return all(r.passed for r in results)

"""FreshQA answer timelines (Section 5.1, temporal subset).

For every question id, walk the versions in date order and collapse consecutive versions
whose answers state the same value into segments. `a` is the newest segment's answer, `a'`
the most recent earlier segment with a different value, and `foil_last_valid` the last
version of that segment.

Same-value decisions are rule-based first (src.build.normalize.same_value); pairs the rules
cannot settle are sent to the LLM `answers_same` prompt (Section 5.1, pitfall 4).
"""
from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd
from rapidfuzz import fuzz

from src.build.normalize import normalize, same_value
from src.sources import freshqa


@dataclass
class VersionAnswer:
    version: str
    question: str
    answer: str
    aliases: list[str]


@dataclass
class Timeline:
    id: str
    latest: pd.Series
    versions: list[VersionAnswer]
    excluded_versions: list[str] = field(default_factory=list)  # question text changed
    segments: list[list[VersionAnswer]] = field(default_factory=list)


def match_rows(latest: pd.DataFrame, older: pd.DataFrame, q_sim: int = 90) -> dict[str, int]:
    """Map newest-version ids -> row positions in an older version, by question text.

    FreshQA ids are NOT stable across versions (checked 2026-12-01: joining on `id` matches
    only ~120-185 of 600 questions per older version, while ~550-575 questions reappear
    verbatim). Exact normalized match first, then rapidfuzz ratio >= q_sim; one-to-one.
    """
    old_norm = [normalize(q) for q in older["question"]]
    exact: dict[str, list[int]] = {}
    for i, q in enumerate(old_norm):
        exact.setdefault(q, []).append(i)
    used: set[int] = set()
    out: dict[str, int] = {}
    pending: list[tuple[str, str]] = []
    for qid, q in zip(latest["id"], latest["question"]):
        nq = normalize(q)
        hit = next((i for i in exact.get(nq, []) if i not in used), None)
        if hit is None:
            pending.append((str(qid), nq))
            continue
        used.add(hit)
        out[str(qid)] = hit
    for qid, nq in pending:
        best = max(
            ((i, fuzz.ratio(nq, oq)) for i, oq in enumerate(old_norm) if i not in used),
            key=lambda x: x[1], default=(None, 0),
        )
        if best[0] is not None and best[1] >= q_sim:
            used.add(best[0])
            out[qid] = best[0]
    return out


def build_raw(dfs: dict[str, pd.DataFrame], q_sim: int = 90) -> dict[str, Timeline]:
    """Per-question version lists, keyed by the newest version's id and joined on question
    text (see match_rows). Versions where the question can't be found are listed in
    `excluded_versions`, so a reworded question can't fake an answer change."""
    order = sorted(dfs)
    latest_df = dfs[order[-1]]
    matches = {v: match_rows(latest_df, dfs[v], q_sim) for v in order}
    out: dict[str, Timeline] = {}
    for _, row in latest_df.iterrows():
        qid = str(row["id"])
        tl = Timeline(id=qid, latest=row, versions=[])
        for v in order:
            pos = matches[v].get(qid)
            if pos is None:
                tl.excluded_versions.append(v)
                continue
            r = dfs[v].iloc[pos]
            ans = freshqa.answers(r)
            if not ans:
                continue
            tl.versions.append(VersionAnswer(v, r["question"], ans[0], ans[1:]))
        out[qid] = tl
    return out


def undecided_pairs(tls: dict[str, Timeline]) -> dict[tuple[str, str], dict]:
    """Consecutive answer pairs the rules can't settle -> {(norm_a, norm_b): context}."""
    pending: dict[tuple[str, str], dict] = {}
    for tl in tls.values():
        for prev, cur in zip(tl.versions, tl.versions[1:]):
            if same_value(prev.answer, cur.answer, prev.aliases, cur.aliases) is None:
                k = (normalize(prev.answer), normalize(cur.answer))
                pending.setdefault(k, {"question": cur.question, "a": prev.answer, "b": cur.answer})
    return pending


def segment(tls: dict[str, Timeline], llm_same: dict[tuple[str, str], bool]) -> None:
    """Fill tl.segments using rules + LLM decisions (undecided & missing -> treated as same,
    i.e. conservative: no change is claimed without evidence)."""
    for tl in tls.values():
        segs: list[list[VersionAnswer]] = []
        for va in tl.versions:
            if segs:
                prev = segs[-1][-1]
                s = same_value(prev.answer, va.answer, prev.aliases, va.aliases)
                if s is None:
                    s = llm_same.get((normalize(prev.answer), normalize(va.answer)), True)
                if s:
                    segs[-1].append(va)
                    continue
            segs.append([va])
        tl.segments = segs


def gold_and_foil(tl: Timeline) -> tuple[VersionAnswer, VersionAnswer, list[dict]] | None:
    """(newest answer, foil, compact timeline) or None if the answer never changed.

    The compact timeline lists the first version of each segment with its answer.
    """
    if len(tl.segments) < 2:
        return None
    gold = tl.segments[-1][-1]
    foil_seg = tl.segments[-2]
    foil = foil_seg[-1]
    timeline = [{"version": s[0].version, "answer": s[-1].answer} for s in tl.segments]
    return gold, foil, timeline

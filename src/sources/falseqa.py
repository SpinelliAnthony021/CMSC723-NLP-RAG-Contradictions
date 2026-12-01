"""FalseQA (Hu et al., 2023), github.com/thunlp/FalseQA, `dataset/{train,valid,test}.csv`.

Columns: question, answer, label (1 = false premise, 0 = true premise).
The brief asks to verify how false/true pairs are linked; see `pairing_report()`.
"""
from __future__ import annotations

import difflib

import pandas as pd

from src.sources.hub import gh_fetch, gh_revision
from src.utils import load_config, raw_dir

SOURCE = "falseqa"


def download() -> str:
    cfg = load_config()["sources"][SOURCE]
    rev = gh_revision(cfg["repo"])
    for f in cfg["files"]:
        gh_fetch(SOURCE, cfg["repo"], rev, f, raw_dir(SOURCE) / f.split("/")[-1], cfg["license"])
    return rev


def load(split: str = "test") -> pd.DataFrame:
    df = pd.read_csv(raw_dir(SOURCE) / f"{split}.csv", dtype={"question": str, "answer": str})
    df.columns = [c.strip().lower() for c in df.columns]
    df["label"] = df["label"].astype(int)
    df.insert(0, "row", range(len(df)))
    return df


def _ratio(a: str, b: str) -> float:
    return difflib.SequenceMatcher(None, a.lower(), b.lower(), autojunk=False).ratio()


def find_pairs(df: pd.DataFrame, min_ratio: float = 0.6) -> list[tuple[int, int, float]]:
    """Link each false-premise question to its most similar true-premise question.

    FalseQA has no pair id, so pairs are recovered by greedy best-match on string
    similarity (one-to-one). Returns (false_row, true_row, difflib ratio).
    """
    from rapidfuzz import fuzz, process

    fp = df[df["label"] == 1]
    tp = df[df["label"] == 0]
    t_rows = tp["row"].tolist()
    t_q = [q.lower() for q in tp["question"]]
    cands = []
    for fr, fq in zip(fp["row"], fp["question"]):
        hit = process.extractOne(fq.lower(), t_q, scorer=fuzz.ratio)
        if hit is None:
            continue
        _, _, idx = hit
        r = _ratio(fq, tp["question"].iloc[idx])
        if r >= min_ratio:
            cands.append((fr, t_rows[idx], r))
    cands.sort(key=lambda x: -x[2])
    used_t, out = set(), []
    for fr, tr, r in cands:
        if tr in used_t:
            continue
        used_t.add(tr)
        out.append((int(fr), int(tr), round(r, 3)))
    return sorted(out)


def pairing_report(df: pd.DataFrame) -> dict:
    """How are pairs laid out? Checks adjacency of matched rows."""
    pairs = find_pairs(df)
    adjacent = sum(1 for f, t, _ in pairs if abs(f - t) == 1)
    return {
        "rows": len(df),
        "false_premise": int((df["label"] == 1).sum()),
        "true_premise": int((df["label"] == 0).sum()),
        "matched_pairs(ratio>=0.6)": len(pairs),
        "pairs_on_adjacent_rows": adjacent,
    }


def positional_pairs(df: pd.DataFrame) -> pd.DataFrame:
    """Verified layout (2026-12-01): each split lists all false-premise questions first,
    then the true-premise questions in the same order, so row i pairs with row i + n/2
    (654/658 similarity matches in test have exactly that offset). Returns one row per pair
    with the difflib ratio, so low-similarity pairs can be inspected or dropped.
    """
    half = len(df) // 2
    fp, tp = df.iloc[:half].reset_index(drop=True), df.iloc[half:].reset_index(drop=True)
    if not ((fp["label"] == 1).all() and (tp["label"] == 0).all()):
        raise ValueError("FalseQA split is not laid out as [all FP][all TP]")
    return pd.DataFrame({
        "pair_idx": range(half),
        "false_q": fp["question"], "false_answer": fp["answer"],
        "true_q": tp["question"], "true_answer": tp["answer"],
        "ratio": [round(_ratio(a, b), 3) for a, b in zip(fp["question"], tp["question"])],
    })

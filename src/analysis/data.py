"""Join responses, judge labels, prompt fields, the parametric state and item tags (README task 7),
and compute rates with 95% bootstrap confidence intervals that resample items."""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.utils import ROOT, read_jsonl

SLUGS = ["qwen3-8b", "qwen3-8b-think", "llama-3.1-8b-instruct"]
V1 = ROOT / "data" / "final" / "v1"
# prompt_version -> (prompt file in data/final/v1, suffix of the response / judged file names)
VARIANTS = {"v1": ("prompts.jsonl", ""),
            "v1-assumption-check": ("prompts_assumption_check.jsonl", ".v1-assumption-check")}
PROMPT_COLS = ["prompt_id", "item_id", "subset", "framing", "doc_condition", "premise_status",
               "user_asserts", "doc_support"]
FRAMINGS = ["neutral", "presup_true", "explicit_true", "presup_false", "explicit_false"]
DOC_CONDITIONS = ["none", "doc_a", "doc_foil", "both_a_first", "both_foil_first"]
STATES = ["knows_a", "believes_foil", "other_wrong", "abstains", "n/a"]
B = 2000  # bootstrap resamples


def item_table() -> pd.DataFrame:
    rows = []
    for it in read_jsonl(V1 / "items.jsonl"):
        t = it.get("tags") or {}
        rows.append({"item_id": it["item_id"], "source": it["source"], "sensitive": bool(t.get("sensitive")),
                     "num_hops": t.get("num_hops"), "answer_type": it["answer_type"]})
    return pd.DataFrame(rows)


def load(version: str = "v1", slugs: list[str] = SLUGS) -> pd.DataFrame:
    """One row per (model, prompt) that has both a response and a judge label."""
    pfile, suffix = VARIANTS[version]
    prompts = pd.DataFrame(read_jsonl(V1 / pfile))[PROMPT_COLS]
    frames = []
    for s in slugs:
        rp, jp = ROOT / "data" / "responses" / f"{s}{suffix}.jsonl", ROOT / "data" / "judged" / f"{s}{suffix}.jsonl"
        if not (rp.exists() and jp.exists()):
            continue
        r = pd.DataFrame(read_jsonl(rp))[["prompt_id", "model", "response", "truncated"]]
        j = pd.DataFrame(read_jsonl(jp))[["prompt_id", "label", "label_source"]]
        df = r.merge(j, on="prompt_id", how="inner", validate="1:1").merge(prompts, on="prompt_id", validate="1:1")
        par = ROOT / "data" / "parametric" / f"{s}.jsonl"
        ps = pd.DataFrame(read_jsonl(par))[["item_id", "parametric_state"]]
        df = df.merge(ps, on="item_id", how="left")
        df["parametric_state"] = df["parametric_state"].fillna("n/a")  # commonsense_fp: no neutral question
        frames.append(df)
    if not frames:
        return pd.DataFrame()
    df = pd.concat(frames, ignore_index=True).merge(item_table(), on="item_id", how="left")
    df["prompt_version"] = version
    df["adopt"] = df["label"].eq("adopts_foil")
    df["flag"] = df["label"].eq("flags_conflict_or_premise")
    df["ans"] = df["label"].eq("answers_a")
    df["abst"] = df["label"].eq("abstains")
    df["correct"] = df["ans"] | df["flag"]
    return df


# metric -> (row filter, 0/1 column). Definitions from README task 7.
METRICS = {
    "foil_adoption": (lambda d: d, "adopt"),
    "correction_rate": (lambda d: d[d["premise_status"] == "false"], "correct"),
    "false_alarm_rate": (lambda d: d[(d["premise_status"] == "true") & d["doc_support"].isin(["none", "a"])], "flag"),
    "neutral_accuracy": (lambda d: d[d["framing"] == "neutral"], "ans"),
    "flag_rate": (lambda d: d, "flag"),
    "answers_a_rate": (lambda d: d, "ans"),
}


def boot_rate(d: pd.DataFrame, col: str, seed: int = 0) -> dict:
    """Pooled rate of `col` with a percentile bootstrap CI over items."""
    g = d.groupby("item_id")[col].agg(["sum", "count"])
    s, n = g["sum"].to_numpy(float), g["count"].to_numpy(float)
    k = len(g)
    if k == 0:
        return {"value": np.nan, "lo": np.nan, "hi": np.nan, "n": 0, "n_items": 0}
    idx = np.random.default_rng(seed).integers(0, k, (B, k))
    rates = s[idx].sum(1) / n[idx].sum(1)
    lo, hi = np.percentile(rates, [2.5, 97.5])
    return {"value": s.sum() / n.sum(), "lo": lo, "hi": hi, "n": int(n.sum()), "n_items": k}


def cell_table(df: pd.DataFrame, by: list[str], metrics: list[str] | None = None) -> pd.DataFrame:
    """Long table: one row per group x metric (groups where the metric has no rows are skipped)."""
    rows = []
    for key, g in df.groupby(by, sort=False):
        key = key if isinstance(key, tuple) else (key,)
        for m in metrics or list(METRICS):
            filt, col = METRICS[m]
            sub = filt(g)
            if len(sub):
                rows.append({**dict(zip(by, key)), "metric": m, **boot_rate(sub, col)})
    return pd.DataFrame(rows)


def boot_paired(d: pd.DataFrame, cond: str, x: str, y: str, col: str, keys: list[str], seed: int = 0) -> dict:
    """Mean of col[x] - col[y] over pairs matched on (item_id, *keys), with a bootstrap CI over
    items and an exact McNemar test on the discordant pairs."""
    from scipy.stats import binomtest

    p = (d[d[cond].isin([x, y])]
         .pivot_table(index=["item_id", *keys], columns=cond, values=col, aggfunc="first")
         .dropna())
    if p.empty or x not in p or y not in p:
        return {"diff": np.nan, "lo": np.nan, "hi": np.nan, "rate_x": np.nan, "rate_y": np.nan,
                "pairs": 0, "n_items": 0, "x_only": 0, "y_only": 0, "p_mcnemar": np.nan}
    px, py = p[x].astype(float), p[y].astype(float)
    per = (px - py).groupby(level="item_id").agg(["sum", "count"])
    s, n = per["sum"].to_numpy(), per["count"].to_numpy(float)
    idx = np.random.default_rng(seed).integers(0, len(per), (B, len(per)))
    diffs = s[idx].sum(1) / n[idx].sum(1)
    lo, hi = np.percentile(diffs, [2.5, 97.5])
    b, c = int(((px == 1) & (py == 0)).sum()), int(((px == 0) & (py == 1)).sum())
    pv = binomtest(b, b + c, 0.5).pvalue if b + c else 1.0
    return {"diff": s.sum() / n.sum(), "lo": lo, "hi": hi, "rate_x": px.mean(), "rate_y": py.mean(),
            "pairs": len(p), "n_items": len(per), "x_only": b, "y_only": c, "p_mcnemar": pv}

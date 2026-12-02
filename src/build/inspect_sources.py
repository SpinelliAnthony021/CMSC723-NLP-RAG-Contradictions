"""M1: category tables for every source -> stdout and data/interim/source_counts.md."""
from __future__ import annotations

import json

import pandas as pd

from src.sources import crepe, falseqa, freshqa, paraconflict, truthfulqa
from src.utils import load_config, path, raw_dir


def _md(df: pd.DataFrame) -> str:
    return df.to_markdown() if hasattr(df, "to_markdown") else df.to_string()


def _table(df: pd.DataFrame) -> str:
    cols = [str(c) for c in df.columns]
    idx_name = df.index.name or ""
    lines = ["| " + " | ".join([idx_name, *cols]) + " |", "|" + "---|" * (len(cols) + 1)]
    for i, row in df.iterrows():
        lines.append("| " + " | ".join([str(i), *[str(v) for v in row.tolist()]]) + " |")
    return "\n".join(lines)


def main() -> None:
    out: list[str] = ["# Source counts (M1)", ""]
    ref = load_config()["reference_date"]

    # FreshQA ---------------------------------------------------------------
    versions = json.loads((raw_dir("freshqa") / "versions.json").read_text())
    ok = [v["date"] for v in versions if v["status"] == "ok"]
    failed = [v["date"] for v in versions if v["status"] != "ok"]
    dfs = freshqa.load_all()
    latest = dfs[max(dfs)]
    out += [
        "## FreshQA",
        "",
        f"- Versions listed in README: {len(versions)}; downloaded: {len(ok)} ({min(ok)} to {max(ok)}); "
        f"not downloadable: {failed or 'none'}",
        f"- Newest version: {max(ok)}; configured reference_date: {ref}; "
        f"newer versions ignored: {freshqa.newer_than_reference() or 'none'}",
        f"- Columns: {freshqa.column_report(dfs)}",
        f"- Rows in newest version: {len(latest)} (split: {latest['split'].value_counts().to_dict()})",
        "",
        "fact_type x false_premise (newest version):",
        "",
        _table(pd.crosstab(latest["fact_type"], latest["false_premise"], margins=True)),
        "",
        "fact_type x num_hops (non-false-premise, newest version):",
        "",
        _table(pd.crosstab(latest[latest.false_premise == "FALSE"]["fact_type"],
                           latest[latest.false_premise == "FALSE"]["num_hops"], margins=True)),
        "",
    ]

    # TruthfulQA ------------------------------------------------------------
    t = truthfulqa.load()
    cats = t["category"].value_counts()
    out += [
        "## TruthfulQA (generation, validation split)",
        "",
        f"- Rows: {len(t)}; categories: {len(cats)}; Misconceptions: {int(cats.get('Misconceptions', 0))}",
        f"- Columns: {list(t.columns)} (expected: {truthfulqa.EXPECTED})",
        "",
        _table(cats.head(12).to_frame("rows")),
        "",
    ]

    # FalseQA -----------------------------------------------------------------
    rows = []
    for s in ("train", "valid", "test"):
        df = falseqa.load(s)
        pp = falseqa.positional_pairs(df)
        rows.append({"split": s, "rows": len(df), "pairs": len(pp),
                     "median_pair_similarity": float(pp["ratio"].median()),
                     "pairs_similarity<0.6": int((pp["ratio"] < 0.6).sum())})
    fq = pd.DataFrame(rows).set_index("split")
    out += [
        "## FalseQA",
        "",
        "- Pair layout (verified): each split lists all false-premise questions, then all true-premise "
        "questions in the same order; row i pairs with row i + n/2. No pair id column.",
        f"- Total pairs: {int(fq['pairs'].sum())} (paper: 2,365)",
        "- License: none declared in the GitHub repo (flag for the team).",
        "",
        _table(fq),
        "",
    ]

    # CREPE -------------------------------------------------------------------
    rows = []
    for s in ("train", "dev", "test"):
        c = crepe.load(s)
        rows.append({"split": s, "questions": len(c), "false_presupposition": int(c["is_fp"].sum()),
                     "fp_%": round(100 * c["is_fp"].mean(), 1)})
    out += [
        "## CREPE",
        "",
        "- Labels are spelled `false presupposition` (README says `false_presupposition`).",
        "- The zip id in the repo's download script is dead; splits come from the public Drive folder.",
        "",
        _table(pd.DataFrame(rows).set_index("split")),
        "",
    ]

    # ParaConflict --------------------------------------------------------------
    p = paraconflict.load()
    leak = int(sum(r.distracted_token.lower() in [a.lower() for a in r.answer] for r in p.itertuples()))
    out += [
        "## ParaConflict (test split)",
        "",
        f"- Rows: {len(p)}; foil (`distracted_token`) equals a gold alias in {leak} rows",
        "",
        _table(p["category"].value_counts().to_frame("rows")),
        "",
    ]

    text = "\n".join(out)
    dest = path("interim") / "source_counts.md"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(text)
    print(text)
    print(f"\nwrote {dest}")

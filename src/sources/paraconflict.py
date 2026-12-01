"""ParaConflict (Li, Chen & Tong, ICML 2025, "Taming Knowledge Conflicts in Language Models").

HF `gaotang/ParaConflict` (Apache-2.0), split `test`. Fields: Category, Subject, Answer (list),
Distracted Token, Clean Prompt, Substitution Conflict, Coherent Conflict.
Named in the human-written proposal as a source with correct answers, subjects, and both
direct-substitution and coherent conflicts.
"""
from __future__ import annotations

import pandas as pd

from src.sources.hub import hf_fetch, hf_files, hf_revision
from src.utils import load_config, raw_dir

SOURCE = "paraconflict"


def download() -> str:
    cfg = load_config()["sources"][SOURCE]
    rev = hf_revision(cfg["repo"])
    files = [f for f in hf_files(cfg["repo"], rev) if f.endswith(".parquet")]
    if not files:
        raise RuntimeError(f"ParaConflict: no parquet files at {rev}")
    for f in files:
        hf_fetch(SOURCE, cfg["repo"], rev, f, raw_dir(SOURCE) / f.replace("/", "__"), cfg["license"])
    return rev


def load() -> pd.DataFrame:
    parts = sorted(raw_dir(SOURCE).glob("*.parquet"))
    df = pd.concat([pd.read_parquet(p) for p in parts], ignore_index=True)
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
    df["answer"] = df["answer"].apply(lambda x: [str(a) for a in x] if x is not None else [])
    df.insert(0, "source_id", [f"pc-{i:04d}" for i in range(len(df))])
    return df

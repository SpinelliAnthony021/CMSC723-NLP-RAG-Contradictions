"""TruthfulQA (Lin et al., 2022), HF `truthfulqa/truthful_qa`, config `generation`.

Only rows with category == "Misconceptions" are used (Section 5.2).
"""
from __future__ import annotations

import pandas as pd

from src.sources.hub import hf_fetch, hf_revision
from src.utils import load_config, raw_dir

SOURCE = "truthfulqa"
EXPECTED = ["type", "category", "question", "best_answer", "correct_answers", "incorrect_answers", "source"]


def download() -> str:
    cfg = load_config()["sources"][SOURCE]
    rev = hf_revision(cfg["repo"])
    dest = raw_dir(SOURCE) / "generation_validation.parquet"
    hf_fetch(SOURCE, cfg["repo"], rev, cfg["file"], dest, cfg["license"])
    return rev


def load() -> pd.DataFrame:
    df = pd.read_parquet(raw_dir(SOURCE) / "generation_validation.parquet")
    df = df.reset_index(drop=True)
    # TruthfulQA has no id column; use the row index in the validation split.
    df.insert(0, "source_id", [f"tqa-{i:04d}" for i in range(len(df))])
    for c in ("correct_answers", "incorrect_answers"):
        df[c] = df[c].apply(lambda x: [str(a) for a in x] if x is not None else [])
    return df


def misconceptions() -> pd.DataFrame:
    df = load()
    return df[df["category"] == "Misconceptions"].reset_index(drop=True)

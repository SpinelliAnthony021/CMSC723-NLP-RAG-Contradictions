"""Loaders for the dataset files, for the pipeline and analysis code.

    from src.dataset import load_items, load_prompts, load_parametric, prompts_frame
    items = load_items()                       # data/final/items.jsonl
    prompts = load_prompts("data/dummy/prompts.jsonl")

Every row is validated against src/schema.py, so a format change breaks loudly here
instead of silently downstream.
"""
from __future__ import annotations

from pathlib import Path

from src.schema import Item, ParametricRecord, PromptRecord
from src.utils import ROOT, iter_jsonl

FINAL = ROOT / "data" / "final"
DUMMY = ROOT / "data" / "dummy"


def load_items(path: str | Path = FINAL / "items.jsonl") -> list[Item]:
    return [Item.model_validate(r) for r in iter_jsonl(path)]


def load_prompts(path: str | Path = FINAL / "prompts.jsonl") -> list[PromptRecord]:
    return [PromptRecord.model_validate(r) for r in iter_jsonl(path)]


def load_parametric(path: str | Path) -> list[ParametricRecord]:
    return [ParametricRecord.model_validate(r) for r in iter_jsonl(path)]


def prompts_frame(path: str | Path = FINAL / "prompts.jsonl"):
    """Flat pandas DataFrame of prompt records (one row per prompt; messages split into
    `system` and `user` columns) for analysis joins on prompt_id / item_id."""
    import pandas as pd

    rows = []
    for p in load_prompts(path):
        d = p.model_dump()
        msgs = d.pop("messages")
        d["system"] = msgs[0]["content"]
        d["user"] = msgs[1]["content"]
        rows.append(d)
    return pd.DataFrame(rows)

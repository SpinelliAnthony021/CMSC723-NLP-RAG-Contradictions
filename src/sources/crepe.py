"""CREPE (Yu et al., 2023): ELI5 questions with annotated false presuppositions.

Human proposal: compare naturally occurring false premises (CREPE) with constructed
ones (FalseQA). The labeled splits are downloaded one by one from the public Drive folder.
Fields: id, question, comment, labels, presuppositions, corrections, passages (25 c-REALM
Wikipedia passages per question).
"""
from __future__ import annotations

import pandas as pd

from src.sources._download import fetch, record, rel
from src.utils import load_config, raw_dir, read_jsonl

SOURCE = "crepe"


def download() -> str:
    cfg = load_config()["sources"][SOURCE]
    d = raw_dir(SOURCE)
    for name, fid in cfg["gdrive_files"].items():
        dest = d / name
        fetch(
            "https://drive.usercontent.google.com/download", dest,
            params={"id": fid, "export": "download", "confirm": "t"}, timeout=600,
        )
        if dest.read_bytes()[:1] != b"{":
            dest.unlink()
            raise RuntimeError(f"CREPE {name}: Drive did not return JSONL; download it by hand into {d}")
        record(SOURCE, rel(dest), f"https://drive.google.com/file/d/{fid}", license=cfg["license"])
    return f"{len(cfg['gdrive_files'])} labeled splits"


def load(split: str = "dev") -> pd.DataFrame:
    df = pd.DataFrame(read_jsonl(raw_dir(SOURCE) / f"{split}.jsonl"))
    # Labels are spelled "false presupposition" in the files (README says false_presupposition).
    # A [false presupposition, normal] label (annotator disagreement, train only) is not counted as FP.
    def _is_fp(ls) -> bool:
        ls = {str(x).replace("_", " ").strip().lower() for x in ls}
        return "false presupposition" in ls and "normal" not in ls

    df["is_fp"] = df["labels"].apply(_is_fp)
    return df

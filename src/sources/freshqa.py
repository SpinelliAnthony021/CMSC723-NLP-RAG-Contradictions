"""FreshQA (Vu et al., 2024): every version is a Google Sheet linked from the repo README.

download(): parse the README version list, export each sheet as CSV into data/raw/freshqa/.
load_version(): find the header row (the row containing `question` and `answer_0`) and
return a clean DataFrame. load_all(): {iso_date: DataFrame}.
"""
from __future__ import annotations

import io
import json
import re
import time
from datetime import datetime
from pathlib import Path

import pandas as pd
import requests

from src.sources._download import UA, fetch, record, rel
from src.utils import load_config, raw_dir

SOURCE = "freshqa"
_LINK = re.compile(
    r"\[FreshQA ([A-Za-z]+\.? \d{1,2}, \d{4})\]\((https://docs\.google\.com/spreadsheets/d/([\w-]+)/[^)]*)\)"
)
EXPECTED_COLS = [
    "id", "split", "question", "effective_year", "next_review", "false_premise",
    "num_hops", "fact_type", "source", *[f"answer_{i}" for i in range(10)], "note",
]


def _parse_date(s: str) -> str:
    s = s.replace(".", "")
    for fmt in ("%B %d, %Y", "%b %d, %Y"):
        try:
            return datetime.strptime(s, fmt).date().isoformat()
        except ValueError:
            pass
    raise ValueError(f"unparseable FreshQA date: {s!r}")


def list_versions(readme_text: str) -> list[dict[str, str]]:
    """All versions linked from the README, newest first: {date, sheet_id, url, resourcekey}."""
    out, seen = [], set()
    for label, url, sheet_id in _LINK.findall(readme_text):
        iso = _parse_date(label)
        if iso in seen:
            continue
        seen.add(iso)
        rk = re.search(r"resourcekey=([\w-]+)", url)
        out.append({"date": iso, "sheet_id": sheet_id, "url": url, "resourcekey": rk.group(1) if rk else ""})
    return sorted(out, key=lambda v: v["date"], reverse=True)


def download(force: bool = False) -> list[dict[str, str]]:
    cfg = load_config()["sources"]["freshqa"]
    d = raw_dir(SOURCE)
    readme = requests.get(cfg["repo_readme"], headers=UA, timeout=60).text
    (d / "README.snapshot.md").write_text(readme)
    record(SOURCE, rel(d / "README.snapshot.md"), cfg["repo_readme"])
    versions = list_versions(readme)
    for v in versions:
        dest = d / f"freshqa_{v['date']}.csv"
        v["status"] = "ok"
        if dest.exists() and not force:
            continue
        url = f"https://docs.google.com/spreadsheets/d/{v['sheet_id']}/export"
        params = {"format": "csv"}
        if v["resourcekey"]:
            params["resourcekey"] = v["resourcekey"]
        try:
            fetch(url, dest, params=params, retries=2)
        except RuntimeError as e:
            v["status"] = f"failed: {str(e)[-60:]}"
            print(f"  freshqa {v['date']}: download failed (not public?) - skipped")
            continue
        head = dest.read_bytes()[:200].lower()
        if b"<html" in head or b"<!doctype" in head:
            dest.unlink()
            v["status"] = "failed: got HTML instead of CSV"
            print(f"  freshqa {v['date']}: got HTML instead of CSV - skipped")
            continue
        record(SOURCE, rel(dest), v["url"], version=v["date"], export="csv")
        time.sleep(0.5)
    (d / "versions.json").write_text(json.dumps(versions, indent=1))
    return versions


def versions_on_disk(upto: str | None = None) -> list[str]:
    """ISO dates of the FreshQA CSVs on disk, oldest first, up to and including `upto`
    (default: the configured reference_date). A version newer than reference_date is ignored,
    so a fresh download can never silently change "latest" (team decision 2026-12-01)."""
    upto = upto or load_config()["reference_date"]
    found = (p.stem.removeprefix("freshqa_") for p in raw_dir(SOURCE).glob("freshqa_*.csv"))
    return sorted(v for v in found if v <= upto)


def newer_than_reference() -> list[str]:
    """Versions on disk newer than reference_date (reported by `inspect`, never loaded)."""
    ref = load_config()["reference_date"]
    return sorted(v for v in (p.stem.removeprefix("freshqa_") for p in raw_dir(SOURCE).glob("freshqa_*.csv"))
                  if v > ref)


def _norm_col(c: str) -> str:
    return re.sub(r"\s+", "_", str(c).strip().lower())


def load_version(iso: str) -> pd.DataFrame:
    p: Path = raw_dir(SOURCE) / f"freshqa_{iso}.csv"
    raw = pd.read_csv(p, header=None, dtype=str, keep_default_na=False)
    header_row = None
    for i in range(min(len(raw), 30)):
        cells = {_norm_col(c) for c in raw.iloc[i].tolist()}
        if "question" in cells and "answer_0" in cells:
            header_row = i
            break
    if header_row is None:
        raise ValueError(f"{p.name}: no header row with `question` and `answer_0`")
    df = raw.iloc[header_row + 1 :].copy()
    df.columns = [_norm_col(c) for c in raw.iloc[header_row].tolist()]
    df = df.loc[:, [c for c in df.columns if c]]  # drop unnamed trailing columns
    df = df[df["question"].str.strip() != ""].reset_index(drop=True)
    for c in df.columns:
        df[c] = df[c].astype(str).str.strip()
    df.attrs["version"] = iso
    df.attrs["header_row"] = header_row
    return df


def load_all() -> dict[str, pd.DataFrame]:
    return {v: load_version(v) for v in versions_on_disk()}


def answers(row: pd.Series) -> list[str]:
    """answer_0 plus non-empty alternatives answer_1..9 (used as aliases)."""
    out = []
    for i in range(10):
        a = str(row.get(f"answer_{i}", "") or "").strip()
        if a and a.lower() != "nan":
            out.append(a)
    return out


def column_report(dfs: dict[str, pd.DataFrame]) -> str:
    """Compare actual columns with the brief's expected columns (the brief says 'verify')."""
    lines = []
    for v, df in sorted(dfs.items()):
        missing = [c for c in EXPECTED_COLS if c not in df.columns]
        extra = [c for c in df.columns if c not in EXPECTED_COLS]
        if missing or extra:
            lines.append(f"{v}: missing={missing} extra={extra}")
    return "\n".join(lines) if lines else "all versions match the expected columns"


def read_csv_text(text: str) -> pd.DataFrame:  # used by tests
    return pd.read_csv(io.StringIO(text), header=None, dtype=str, keep_default_na=False)

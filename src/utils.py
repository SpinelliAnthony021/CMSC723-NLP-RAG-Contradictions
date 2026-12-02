"""Shared helpers: repo paths, config loading, JSONL I/O, hashing, dropped-candidate log."""
from __future__ import annotations

import hashlib
import json
import os
from datetime import date, datetime, timezone
from functools import lru_cache
from pathlib import Path
from typing import Any, Iterable, Iterator

import yaml

ROOT = Path(__file__).resolve().parent.parent


@lru_cache(maxsize=None)
def load_config(name: str = "dataset") -> dict[str, Any]:
    with open(ROOT / "configs" / f"{name}.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)


# With BUILD_RUN_DIR set (e.g. data/pilot_gemma4), a run's outputs go to <run>/interim,
# <run>/final and <run>/logs/llm_calls.jsonl, so builds with different generators can run side
# by side. Sources (raw), the LLM cache and parametric outputs stay shared.
_RUN_KEYS = {"interim": "interim", "final": "final", "llm_log": "logs/llm_calls.jsonl"}


def path(key: str) -> Path:
    """Resolve a path from configs/dataset.yaml `paths` (relative to repo root)."""
    run = os.environ.get("BUILD_RUN_DIR")
    if run and key in _RUN_KEYS:
        p = (ROOT / run / _RUN_KEYS[key]).resolve()
        (p if key != "llm_log" else p.parent).mkdir(parents=True, exist_ok=True)
        return p
    p = ROOT / load_config()["paths"][key]
    return p


def raw_dir(source: str) -> Path:
    d = path("raw") / source
    d.mkdir(parents=True, exist_ok=True)
    return d


def read_jsonl(p: Path | str) -> list[dict[str, Any]]:
    p = Path(p)
    if not p.exists():
        return []
    with open(p, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def iter_jsonl(p: Path | str) -> Iterator[dict[str, Any]]:
    with open(p, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def write_jsonl(p: Path | str, rows: Iterable[dict[str, Any]]) -> int:
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    with open(p, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
            n += 1
    return n


def append_jsonl(p: Path | str, row: dict[str, Any]) -> None:
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(p: Path | str) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def stable_hash_int(s: str, salt: int | str = 0) -> int:
    """Deterministic (process-independent) hash used for per-item choices."""
    return int(hashlib.sha256(f"{salt}:{s}".encode()).hexdigest(), 16)


def today() -> str:
    return date.today().isoformat()


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class DropLog:
    """Collects dropped candidates; written to data/interim/dropped.jsonl by each stage.

    Every drop carries the stage, source, source_id and a machine-readable reason
    (Section 4: never drop anything silently).
    """

    def __init__(self, stage: str):
        self.stage = stage
        self.rows: list[dict[str, Any]] = []

    def drop(self, source: str, source_id: str, reason: str, **extra: Any) -> None:
        self.rows.append(
            {"stage": self.stage, "source": source, "source_id": str(source_id), "reason": reason, **extra}
        )

    def save(self, p: Path | None = None) -> Path:
        """Replace this stage's rows in dropped.jsonl, keeping other stages' rows."""
        p = p or path("interim") / "dropped.jsonl"
        kept = [r for r in read_jsonl(p) if r.get("stage") != self.stage]
        write_jsonl(p, kept + self.rows)
        return p

    def counts(self) -> dict[str, int]:
        out: dict[str, int] = {}
        for r in self.rows:
            k = f"{r['source']}:{r['reason']}"
            out[k] = out.get(k, 0) + 1
        return dict(sorted(out.items(), key=lambda kv: -kv[1]))


def env(name: str, default: str | None = None) -> str | None:
    return os.environ.get(name, default)

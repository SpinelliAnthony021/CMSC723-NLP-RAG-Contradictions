"""Dataset build entry point. Run from the repo root with an isolated interpreter:

    python -I run_all.py <stage> [options]

`-I` keeps downloaded files out of the import path; this script adds only the repo root.
Stages: download, inspect, candidates, generate, validate, assemble, apply-review, probe, all
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.cli import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

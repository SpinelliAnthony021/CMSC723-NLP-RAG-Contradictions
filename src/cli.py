"""Stage dispatcher for run_all.py."""
from __future__ import annotations

import argparse
import importlib

SOURCES = ["freshqa", "truthfulqa", "falseqa", "crepe", "paraconflict"]


def _download(only: list[str] | None, force: bool) -> None:
    from src.sources._download import write_sources_md

    for name in only or SOURCES:
        mod = importlib.import_module(f"src.sources.{name}")
        try:
            out = mod.download(force=force) if name == "freshqa" else mod.download()
        except Exception as e:  # report and continue with the other sources
            print(f"[{name}] FAILED: {e}")
            continue
        if name == "freshqa":
            ok = [v for v in out if v["status"] == "ok"]
            print(f"[freshqa] {len(ok)}/{len(out)} versions downloaded, newest {out[0]['date']}")
        elif isinstance(out, list):
            print(f"[{name}] extracted {len(out)} files")
        else:
            print(f"[{name}] ok: {out}")
    print("wrote", write_sources_md())


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="run_all.py")
    sub = ap.add_subparsers(dest="stage", required=True)
    d = sub.add_parser("download", help="M1: download all raw sources")
    d.add_argument("--only", nargs="*", default=None, choices=SOURCES)
    d.add_argument("--force", action="store_true")
    sub.add_parser("inspect", help="M1: print category tables for every source")
    sub.add_parser("dummy", help="write a small dummy dataset in the final format to data/dummy/")
    args = ap.parse_args(argv)

    if args.stage == "download":
        _download(args.only, args.force)
    elif args.stage == "inspect":
        from src.build.inspect_sources import main as inspect_main

        inspect_main()
    elif args.stage == "dummy":
        from src.build.dummy import main as dummy_main

        dummy_main()
    return 0

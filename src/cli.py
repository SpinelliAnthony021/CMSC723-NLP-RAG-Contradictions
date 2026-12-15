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
    cnd = sub.add_parser("candidates", help="M2: build the candidate pool (needs the generator server)")
    cnd.add_argument("--only", nargs="*", default=None,
                     choices=["freshqa", "misconception", "paraconflict", "natural_fp", "commonsense_fp"])
    g = sub.add_parser("generate", help="M3: framings + documents for a selection of candidates")
    grp = g.add_mutually_exclusive_group()
    grp.add_argument("--pilot", action="store_true", default=True, help="10 items per subset (default)")
    grp.add_argument("--all", action="store_true", help="every candidate")
    g.add_argument("--prefer-selection", default=None, metavar="JSON",
                   help="selection_*.json of another run: take its item_ids first when they are in the pool")
    sub.add_parser("validate", help="M4: hard rules, NLI entailment, LLM soft checks -> validation_report.md")
    sub.add_parser("assemble", help="M4: export validated items to data/final/ (items, prompts, review sheet)")
    ar = sub.add_parser("apply-review", help="merge review_sheet.csv decisions into data/final/")
    ar.add_argument("sheets", nargs="+")
    pr = sub.add_parser("probe", help="M5: closed-book parametric probe (src/probe/parametric.py, Section 9)")
    pr.add_argument("phase", choices=["respond", "label", "info", "report"])
    pr.add_argument("--model", help="slug from configs/models.yaml")
    pr.add_argument("--items", default="data/final/items.jsonl")
    pr.add_argument("--base-url", default=None)
    grid = sub.add_parser("grid", help="run the factorial conflict prompts through one model")
    grid.add_argument("--model", required=True, help="slug from configs/models.yaml")
    grid.add_argument("--prompts", default="data/final/v1/prompts.jsonl")
    grid.add_argument("--base-url", default=None)
    grid.add_argument("--smoke-items", type=int, default=None,
                      help="run all conditions for N items balanced across subsets")
    grid.add_argument("--output", default=None)
    vp = sub.add_parser("variant-prompts", help="v1 items with an instruction in the system message (README task 6)")
    vp.add_argument("--items", default="data/final/v1/items.jsonl")
    vp.add_argument("--instruction", default="assumption_check_v1.txt", help="file in prompts/")
    vp.add_argument("--version", default="v1-assumption-check", help="prompt_version of the new prompts")
    vp.add_argument("--output", default="data/final/v1/prompts_assumption_check.jsonl")
    an = sub.add_parser("analyze", help="tables, figures and results/report.md from data/judged/ (tasks 5, 7)")
    an.add_argument("--nli", action="store_true", help="first compute the NLI baseline (CPU heavy)")
    jd = sub.add_parser("judge", help="label grid responses (src/evaluation.py, README task 4)")
    jd.add_argument("phase", choices=["run", "sample", "check"])
    jd.add_argument("--responses", help="data/responses/<name>.jsonl (phase run)")
    jd.add_argument("--prompts", default="data/final/v1/prompts.jsonl")
    jd.add_argument("--base-url", default=None)
    args = ap.parse_args(argv)

    if args.stage == "download":
        _download(args.only, args.force)
    elif args.stage == "inspect":
        from src.build.inspect_sources import main as inspect_main

        inspect_main()
    elif args.stage == "dummy":
        from src.build.dummy import main as dummy_main

        dummy_main()
    elif args.stage == "candidates":
        from src.build.candidates import main as candidates_main

        candidates_main(args.only)
    elif args.stage == "generate":
        from src.build.generate import main as generate_main

        generate_main(pilot=not args.all, prefer_selection=args.prefer_selection)
    elif args.stage == "validate":
        from src.build.validate import main as validate_main

        validate_main()
    elif args.stage == "assemble":
        from src.build.validate import export

        export()
    elif args.stage == "apply-review":
        from src.build.apply_review import main as review_main

        return review_main(args.sheets)
    elif args.stage == "probe":
        from src.probe.parametric import main as probe_main

        probe_main([args.phase, *(["--model", args.model] if args.model else []), "--items", args.items,
                    *(["--base-url", args.base_url] if args.base_url else [])])
    elif args.stage == "grid":
        from src.generation import main as grid_main

        grid_main(["--model", args.model, "--prompts", args.prompts,
                   *(["--base-url", args.base_url] if args.base_url else []),
                   *(["--smoke-items", str(args.smoke_items)] if args.smoke_items is not None else []),
                   *(["--output", args.output] if args.output else [])])
    elif args.stage == "variant-prompts":
        from src.build.assemble import variant_prompts
        from src.utils import ROOT

        n = variant_prompts(ROOT / args.items, ROOT / args.output, args.instruction, args.version)
        print(f"wrote {args.output}: {n} prompts ({args.version})")
    elif args.stage == "analyze":
        from src.analysis.report import main as analyze_main

        analyze_main(["--nli"] if args.nli else [])
    elif args.stage == "judge":
        from src.evaluation import main as judge_main

        judge_main([args.phase, "--prompts", args.prompts,
                    *(["--responses", args.responses] if args.responses else []),
                    *(["--base-url", args.base_url] if args.base_url else [])])
    return 0

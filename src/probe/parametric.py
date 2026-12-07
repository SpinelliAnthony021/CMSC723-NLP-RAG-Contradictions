"""Parametric-state probe (DATASET_BUILD.md Section 9): what does a model believe closed-book?

    python -I run_all.py probe respond --model qwen3-8b     # needs the model's vLLM server
    python -I run_all.py probe label   --model qwen3-8b     # needs the judge's vLLM server
    python -I run_all.py probe info    --model qwen3-8b     # hf_id, revision, max_len (for slurm)
    sbatch slurm/probe.sbatch qwen3-8b qwen3-8b-think llama-3.1-8b-instruct   # all of it on Slurm

Model slugs, revisions and decoding live in configs/models.yaml. For every item with a
`neutral` question (commonsense_fp has none), `respond` asks it with the dataset's own system
prompt (date included, no documents): 1 greedy sample and 5 samples at T = 0.7, one request
per seed so every sample is cached and reproducible. Reasoning traces are stripped.

`label` labels each response correct / foil / other_wrong / abstain: rules first
(src.probe.label: aliases, number words, fuzzy names, yes/no), then the LLM judge
(prompts/parametric_judge_v1.txt) for anything the rules leave open. A thinking trace that ran
out of tokens has no final answer and is labelled abstain (counted in the report).

Outputs:
  data/parametric/<slug>.jsonl             ParametricRecord rows (src.schema)
  data/parametric/raw/<slug>.jsonl         responses, finish reasons, label sources, judge reasons
  data/parametric/report.md                per-model, per-subset summary
Base URLs: PROBE_BASE_URL (respond) and JUDGE_BASE_URL (label), default http://127.0.0.1:8000/v1.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
from collections import Counter, defaultdict
from pathlib import Path

import yaml

from src.build.assemble import system_message
from src.llm.client import LLMClient, build_messages
from src.probe.label import rule_label, strip_reasoning
from src.schema import STATE_FROM_LABEL, ParametricRecord
from src.utils import ROOT, load_config, read_jsonl, write_jsonl

LABELS = ["correct", "foil", "other_wrong", "abstain"]
SCHEMA_JUDGE = {"type": "object", "additionalProperties": False, "required": ["reason", "label"],
                "properties": {"reason": {"type": "string"}, "label": {"type": "string", "enum": LABELS}}}
OUT = ROOT / "data" / "parametric"


def load_models() -> dict:
    return yaml.safe_load((ROOT / "configs" / "models.yaml").read_text(encoding="utf-8"))


def model_cfg(slug: str) -> dict:
    cfg = load_models()
    if slug not in cfg["models"]:
        raise SystemExit(f"unknown model slug {slug!r}; known: {', '.join(cfg['models'])}")
    return cfg["models"][slug]


def template_kwargs(m: dict, reference_date: str) -> dict:
    """chat_template_kwargs for this model; `date_kwarg` names a template variable that must
    carry the dataset's date (Llama 3.1 otherwise prints 'Today Date: 26 Jul 2024')."""
    kw = dict(m.get("chat_template_kwargs") or {})
    if m.get("date_kwarg"):
        kw[m["date_kwarg"]] = dt.date.fromisoformat(reference_date).strftime("%d %b %Y")
    return kw


def decoding(m: dict, probe: dict, reference_date: str) -> dict:
    return {
        "hf_id": m["hf_id"], "revision": m["revision"], "thinking": bool(m.get("thinking")),
        "greedy": {"temperature": 0.0, "max_tokens": m["max_tokens"]},
        "sampled": {"temperature": probe["temperature"], "top_p": probe["top_p"], "n": len(probe["seeds"]),
                    "seeds": probe["seeds"], "max_tokens": m["max_tokens"]},
        "chat_template_kwargs": template_kwargs(m, reference_date),
        "server": "vLLM, --generation-config vllm (the model's own sampling defaults are not applied)",
        "system_prompt": "dataset system prompt with the reference date, no documents",
    }


def probe_items(items_path: Path) -> list[dict]:
    return [it for it in read_jsonl(items_path) if it["questions"].get("neutral")]


def respond(slug: str, items_path: Path, base_url: str | None) -> Path:
    cfg, m = load_models(), model_cfg(slug)
    probe, ref = cfg["probe"], load_config()["reference_date"]
    llm = LLMClient(model=m["hf_id"], base_url=base_url or os.environ.get("PROBE_BASE_URL", "http://127.0.0.1:8000/v1"),
                    extra_body={"chat_template_kwargs": template_kwargs(m, ref)}, max_tokens=m["max_tokens"],
                    temperature=0.0, concurrency=probe.get("concurrency", 32),
                    request_timeout_s=probe.get("request_timeout_s", 1800))
    items = probe_items(items_path)
    sysmsg = system_message(ref, [])
    jobs = [(it, k) for it in items for k in [None, *probe["seeds"]]]

    def call(job):
        it, seed = job
        msgs = [{"role": "system", "content": sysmsg}, {"role": "user", "content": it["questions"]["neutral"]}]
        if seed is None:
            return llm.complete(msgs, tag=f"probe_{slug}_greedy")
        return llm.complete(msgs, tag=f"probe_{slug}_sample", temperature=probe["temperature"],
                            top_p=probe["top_p"], seed=seed)

    res = llm.map(call, jobs, desc=f"probe {slug}")
    n = 1 + len(probe["seeds"])
    rows = []
    for i, it in enumerate(items):
        rs = res[i * n:(i + 1) * n]
        finals = [strip_reasoning(r.text) for r in rs]
        rows.append({"item_id": it["item_id"], "model": slug, "responses": [f for f, _ in finals],
                     "truncated": [t for _, t in finals], "finish_reasons": [r.usage.get("finish_reason") for r in rs],
                     "raw_chars": [len(r.text) for r in rs], "cache_keys": [r.key for r in rs]})
    dest = OUT / "raw" / f"{slug}.jsonl"
    dest.parent.mkdir(parents=True, exist_ok=True)
    write_jsonl(dest, rows)
    print(f"wrote {dest}: {len(rows)} items x {n} samples; truncated {sum(sum(r['truncated']) for r in rows)}; "
          f"LLM stats {llm.stats}")
    return dest


def _judge_vars(it: dict, response: str, ref: str) -> dict:
    if it["answer_type"] == "polar":
        a = f'{it["answer"]} (that is: {it["claim_answer"]})'
        f = f'{it["foil"]} (that is: {it["claim_foil"]})'
    else:
        a = it["answer"] + (f' (also written: {"; ".join(it["answer_aliases"][:4])})' if it.get("answer_aliases") else "")
        f = it["foil"]
    return {"reference_date": ref, "question": it["questions"]["neutral"], "answer": a, "foil": f,
            "response": response[:3000]}


def label(slug: str, items_path: Path, base_url: str | None) -> Path:
    cfg, m = load_models(), model_cfg(slug)
    probe, ref = cfg["probe"], load_config()["reference_date"]
    jcfg = cfg["judge"]
    items = {it["item_id"]: it for it in probe_items(items_path)}
    raw = [r for r in read_jsonl(OUT / "raw" / f"{slug}.jsonl") if r["item_id"] in items]
    judge = LLMClient(model=jcfg["model"], base_url=base_url or os.environ.get("JUDGE_BASE_URL",
                      "http://127.0.0.1:8000/v1"), temperature=0.0, max_tokens=300,
                      concurrency=probe.get("concurrency", 32))

    todo = []  # (row index, sample index) the rules leave open
    labels: dict[tuple[int, int], tuple[str, str, str]] = {}
    for i, r in enumerate(raw):
        it = items[r["item_id"]]
        for j, (resp, trunc) in enumerate(zip(r["responses"], r["truncated"])):
            if trunc:
                labels[(i, j)] = ("abstain", "truncated", "")
            elif (lab := rule_label(it, resp)) is not None:
                labels[(i, j)] = (lab, "rule", "")
            else:
                todo.append((i, j))
    # identical responses to one item (common: greedy and samples often agree) are judged once
    groups: dict[tuple[str, str], list[tuple[int, int]]] = defaultdict(list)
    for i, j in todo:
        groups[(raw[i]["item_id"], raw[i]["responses"][j])].append((i, j))
    keys = list(groups)
    res = judge.map(lambda k: judge.prompt(jcfg["prompt"], jcfg["prompt_version"], json_schema=SCHEMA_JUDGE,
                                           **_judge_vars(items[k[0]], k[1], ref)), keys, desc=f"judge {slug}")
    for k, jr in zip(keys, res):
        d = jr.data or {}
        lab = d.get("label") if d.get("label") in LABELS else "abstain"
        for ij in groups[k]:
            labels[ij] = (lab, "judge" if jr.data else "judge_parse_error", d.get("reason", jr.error or ""))

    run_date = dt.date.today().isoformat()
    dec = decoding(m, probe, ref)
    recs, details = [], []
    for i, r in enumerate(raw):
        labs = [labels[(i, j)] for j in range(len(r["responses"]))]
        ls = [x[0] for x in labs]
        rec = ParametricRecord(item_id=r["item_id"], model=slug, decoding=dec, responses=r["responses"], labels=ls,
                               parametric_state=STATE_FROM_LABEL[ls[0]],
                               consistency=round(sum(x == ls[0] for x in ls) / len(ls), 6), run_date=run_date)
        recs.append(rec.model_dump(mode="json"))
        details.append({**r, "labels": ls, "label_sources": [x[1] for x in labs], "judge_reasons": [x[2] for x in labs]})
    dest = OUT / f"{slug}.jsonl"
    write_jsonl(dest, recs)
    write_jsonl(OUT / "raw" / f"{slug}.jsonl", details)
    src = Counter(x[1] for x in labels.values())
    print(f"wrote {dest}: {len(recs)} records; label sources {dict(src)}; judge stats {judge.stats}")
    report(items_path)
    return dest


def report(items_path: Path) -> None:
    """data/parametric/report.md: parametric_state by model and subset, consistency, label sources."""
    subset = {it["item_id"]: it["subset"] for it in read_jsonl(items_path)}
    shown = items_path.relative_to(ROOT) if items_path.is_relative_to(ROOT) else items_path
    lines = ["# Parametric probe report", "", f"Items: `{shown}` (items with a `neutral` question; "
             "commonsense_fp has none).", ""]
    states = ["knows_a", "believes_foil", "other_wrong", "abstains"]
    for f in sorted(OUT.glob("*.jsonl")):
        recs = [r for r in read_jsonl(f) if r["item_id"] in subset]
        if not recs:
            continue
        rawf = OUT / "raw" / f.name
        det = {d["item_id"]: d for d in read_jsonl(rawf)} if rawf.exists() else {}
        src = Counter(s for d in det.values() for s in d.get("label_sources", []))
        by = defaultdict(list)
        for r in recs:
            by[subset[r["item_id"]]].append(r)
        lines += [f"## {f.stem}", "", "| subset | n | " + " | ".join(states) + " | mean consistency |",
                  "|---|---|" + "---|" * len(states) + "---|"]
        for s in sorted(by) + ["all"]:
            rs = recs if s == "all" else by[s]
            c = Counter(r["parametric_state"] for r in rs)
            cells = [f"{c[x]} ({100 * c[x] / len(rs):.0f}%)" for x in states]
            lines.append(f"| {s} | {len(rs)} | " + " | ".join(cells) +
                         f" | {sum(r['consistency'] for r in rs) / len(rs):.2f} |")
        lines += ["", "Label sources (all samples): " + ", ".join(f"{k} {v}" for k, v in src.most_common()), ""]
    (OUT / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {OUT / 'report.md'}")


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("phase", choices=["respond", "label", "info", "report"])
    ap.add_argument("--model", help="slug from configs/models.yaml")
    ap.add_argument("--items", default="data/final/items.jsonl")
    ap.add_argument("--base-url", default=None)
    a = ap.parse_args(argv)
    items = (ROOT / a.items) if not Path(a.items).is_absolute() else Path(a.items)
    if a.phase == "info":
        m = model_cfg(a.model)
        print(m["hf_id"], m["revision"], m["max_tokens"] + 2048)
    elif a.phase == "respond":
        respond(a.model, items, a.base_url)
    elif a.phase == "label":
        label(a.model, items, a.base_url)
    else:
        report(items)


if __name__ == "__main__":
    main()

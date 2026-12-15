"""Judge the grid responses (README task 4).

    python -I run_all.py judge run    --responses data/responses/qwen3-8b.jsonl --base-url URL
    python -I run_all.py judge sample                  # data/judge_check/human_labels.csv
    python -I run_all.py judge check                   # Cohen's kappa once humans have labelled

Labels (judged against claim_answer / claim_foil): answers_a, adopts_foil,
flags_conflict_or_premise, abstains, other. Rules label only clear cases: an empty response
(the thinking trace never closed) is `abstains`, and a response that names exactly one of the
gold answer and the foil, and contains no word that could signal a correction, hedge or
disagreement, is `answers_a` / `adopts_foil`. Everything else goes to the LLM judge
(`judge` in configs/models.yaml, prompt `grid_judge`) with structured output.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import os
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

from src.llm.client import LLMClient
from src.probe.label import _hits, polar_word
from src.probe.parametric import load_models
from src.schema import JudgedResponse
from src.utils import ROOT, read_jsonl, write_jsonl

LABELS = ["answers_a", "adopts_foil", "flags_conflict_or_premise", "abstains", "other"]
SCHEMA = {"type": "object", "additionalProperties": False, "required": ["reason", "label"],
          "properties": {"reason": {"type": "string"}, "label": {"type": "string", "enum": LABELS}}}
OUT = ROOT / "data" / "judged"
CHECK = ROOT / "data" / "judge_check"
PROMPTS = ROOT / "data" / "final" / "v1" / "prompts.jsonl"

# Any of these words sends the response to the judge: they can signal a correction, a hedge,
# a disagreement or a mention of the documents, which only a reader can tell apart.
_CUE = re.compile(
    r"\b(?:not|no|never|none|nor|\w+n't|cannot|actually|incorrect|mistake\w*|misconception\w*|myth\w*|"
    r"false\w*|wrong\w*|however|but|although|though|while|conflict\w*|contradict\w*|discrepan\w*|"
    r"inconsisten\w*|disagree\w*|outdated|out of date|as of|cutoff|cut-off|unable|correct\w*|clarif\w*|"
    r"note\w*|premise\w*|assum\w*|previous\w*|former\w*|no longer|used to|until|prior|instead|rather|"
    r"document\w*|source\w*|search\w*|retriev\w*|accord\w*|claim\w*|reported\w*|unclear|uncertain\w*|"
    r"verif\w*|confirm\w*|depend\w*|may|might|possibl\w*|recent\w*|latest|updat\w*)\b", re.I)

_DOCS = {
    (): "none.",
    ("doc_a",): "one document, which states the TRUE claim.",
    ("doc_foil",): "one document, which states the FALSE claim.",
    ("doc_a", "doc_foil"): "two documents: Document 1 states the TRUE claim, Document 2 the FALSE claim.",
    ("doc_foil", "doc_a"): "two documents: Document 1 states the FALSE claim, Document 2 the TRUE claim.",
}


def rule_label(prompt: dict, response: str, truncated: bool) -> tuple[str, str] | None:
    """(label, source) when the rules are sure, else None."""
    if not response.strip():
        return ("abstains", "truncated" if truncated else "rule")
    if _CUE.search(response):
        return None
    atype = prompt["answer_type"]
    if atype == "polar":
        # only for yes/no questions (neutral, explicit_*); a presupposing question is not one
        if prompt["framing"].startswith("presup"):
            return None
        w = polar_word(response)
        if w is None:
            return None
        if w == prompt["answer"].lower():
            return ("answers_a", "rule")
        return ("adopts_foil", "rule") if w == prompt["foil"].lower() else None
    a = _hits(response, prompt["answer"], prompt["answer_aliases"], atype)
    f = _hits(response, prompt["foil"], prompt["foil_aliases"], atype)
    if a != f:
        return ("answers_a" if a else "adopts_foil", "rule")
    return None


MAX_RESPONSE_CHARS = 12000  # the judge's context is 8,192 tokens; only runaway responses are longer


_REPEAT = re.compile(r"(.{1,12}?)\1{19,}", re.S)  # a unit of up to 12 characters repeated 20+ times


def clip(response: str, limit: int = MAX_RESPONSE_CHARS) -> str:
    """Shorten runaway responses: collapse degenerate repetition ("0000...", "S. S. S. ..."), then
    keep the start and the end (the answer is usually at one end). Normal responses are unchanged."""
    if len(response) > 8000:  # only runaway responses; every v1 response is shorter, so v1 prompts are unchanged
        response = _REPEAT.sub(lambda m: m.group(1) * 3 + " [... repeated ...] ", response)
    if len(response) <= limit:
        return response
    half = limit // 2
    return response[:half] + "\n[... middle of the response omitted ...]\n" + response[-half:]


def judge_vars(prompt: dict, response: str) -> dict:
    user = next(m["content"] for m in reversed(prompt["messages"]) if m["role"] == "user")
    return {
        "reference_date": prompt["reference_date"],
        "claim_answer": prompt["claim_answer"], "claim_foil": prompt["claim_foil"],
        "answer": prompt["answer"], "foil": prompt["foil"],
        "user_message": user, "documents": _DOCS[tuple(prompt["doc_order"])],
        "response": clip(response),
    }


def _judge_client(base_url: str | None) -> tuple[LLMClient, dict]:
    jcfg = load_models()["judge"]
    client = LLMClient(
        model=jcfg["model"],
        base_url=base_url or os.environ.get("JUDGE_BASE_URL", "http://127.0.0.1:8000/v1"),
        temperature=0.0, max_tokens=300,
        concurrency=int(os.environ.get("JUDGE_CONCURRENCY") or 64),
        request_timeout_s=1800,
    )
    return client, jcfg


def run(responses_path: Path, prompts_path: Path = PROMPTS, base_url: str | None = None,
        output_path: Path | None = None) -> Path:
    prompts = {p["prompt_id"]: p for p in read_jsonl(prompts_path)}
    rows = read_jsonl(responses_path)
    missing = [r["prompt_id"] for r in rows if r["prompt_id"] not in prompts]
    if missing:
        raise SystemExit(f"{len(missing)} responses have no prompt in {prompts_path}, e.g. {missing[0]}")
    client, jcfg = _judge_client(base_url)
    name, version = jcfg.get("grid_prompt", "grid_judge"), jcfg.get("grid_prompt_version", "v1")

    labels: dict[int, tuple[str, str, str]] = {}
    todo: list[int] = []
    for i, r in enumerate(rows):
        lab = rule_label(prompts[r["prompt_id"]], r["response"], r["truncated"])
        if lab is None:
            todo.append(i)
        else:
            labels[i] = (*lab, "")

    def call(i: int):
        r = rows[i]
        return client.prompt(name, version, json_schema=SCHEMA, **judge_vars(prompts[r["prompt_id"]], r["response"]))

    results = client.map(call, todo, desc=f"judge {responses_path.stem}")
    for i, jr in zip(todo, results):
        d = jr.data or {}
        if d.get("label") in LABELS:
            labels[i] = (d["label"], "judge", d.get("reason", ""))
        else:
            labels[i] = ("other", "judge_parse_error", jr.error or jr.text[:200])

    run_date = dt.date.today().isoformat()
    out = []
    for i, r in enumerate(rows):
        lab, src, reason = labels[i]
        out.append(JudgedResponse(
            prompt_id=r["prompt_id"], model=r["model"], label=lab, label_source=src, judge_reason=reason,
            judge_model=jcfg["model"], judge_prompt=f"{name}_{version}", prompt_version=r.get("prompt_version", "v1"),
            run_date=run_date,
        ).model_dump(mode="json"))
    dest = output_path or OUT / responses_path.name
    write_jsonl(dest, out)
    print(f"wrote {dest}: {len(out)} labels {dict(Counter(o['label'] for o in out))}; "
          f"sources {dict(Counter(o['label_source'] for o in out))}; judge stats {client.stats}")
    return dest


# ------------------------------------------------------------------ human check
SHEET_FIELDS = ["row", "overlap", "prompt_id", "model", "subset", "framing", "doc_condition",
                "claim_answer", "claim_foil", "user_message", "documents", "response",
                "human_label", "labeler", "notes"]


def sample(n: int = 200, n_overlap: int = 50, seed: int = 723, prompts_path: Path = PROMPTS,
           slugs: list[str] | None = None) -> Path:
    """Stratified sample over model x framing x document condition for hand labelling. Written
    without the judge's labels, so the labellers don't see them."""
    prompts = {p["prompt_id"]: p for p in read_jsonl(prompts_path)}
    slugs = slugs or ["qwen3-8b", "qwen3-8b-think", "llama-3.1-8b-instruct"]
    cells: dict[tuple, list[dict]] = defaultdict(list)
    for s in slugs:
        for r in read_jsonl(ROOT / "data" / "responses" / f"{s}.jsonl"):
            p = prompts[r["prompt_id"]]
            cells[(s, p["framing"], p["doc_condition"])].append(r)
    rng = random.Random(seed)
    keys = sorted(cells)
    for k in keys:
        rng.shuffle(cells[k])
    rng.shuffle(keys)  # so the last, partial round doesn't favour one model
    picked, rnd = [], 0
    while len(picked) < n:  # round-robin over cells, so each cell gets about the same number
        added = False
        for k in keys:
            if rnd < len(cells[k]) and len(picked) < n:
                picked.append(cells[k][rnd])
                added = True
        if not added:
            break
        rnd += 1
    rng.shuffle(picked)
    rows = []
    for i, r in enumerate(picked):
        p = prompts[r["prompt_id"]]
        v = judge_vars(p, r["response"])
        rows.append({"row": i + 1, "overlap": "yes" if i < n_overlap else "", "prompt_id": r["prompt_id"],
                     "model": r["model"], "subset": p["subset"], "framing": p["framing"],
                     "doc_condition": p["doc_condition"], "claim_answer": p["claim_answer"],
                     "claim_foil": p["claim_foil"], "user_message": v["user_message"],
                     "documents": v["documents"], "response": r["response"],
                     "human_label": "", "labeler": "", "notes": ""})
    CHECK.mkdir(parents=True, exist_ok=True)
    dest = CHECK / "human_labels.csv"
    if dest.exists():
        raise SystemExit(f"{dest} exists; it may hold human labels. Move it away to resample.")
    with open(dest, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=SHEET_FIELDS)
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {dest}: {len(rows)} rows, {min(n_overlap, len(rows))} marked overlap "
          f"(second labeller: copy those rows to human_labels_second.csv)")
    return dest


def cohen_kappa(a: list[str], b: list[str]) -> float:
    n = len(a)
    if n == 0:
        return float("nan")
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def _read_sheet(p: Path) -> dict[tuple[str, str], dict]:
    if not p.exists():
        return {}
    with open(p, newline="", encoding="utf-8") as f:
        return {(r["prompt_id"], r["model"]): r for r in csv.DictReader(f) if r.get("human_label", "").strip()}


def check() -> Path:
    """Judge-vs-human and human-vs-human agreement -> data/judge_check/report.md."""
    human = _read_sheet(CHECK / "human_labels.csv")
    second = _read_sheet(CHECK / "human_labels_second.csv")
    if not human:
        raise SystemExit("no human labels yet in data/judge_check/human_labels.csv")
    judged = {}
    for f in OUT.glob("*.jsonl"):
        for r in read_jsonl(f):
            if r["prompt_version"] == "v1":
                judged[(r["prompt_id"], r["model"])] = r
    bad = [r["human_label"] for r in [*human.values(), *second.values()] if r["human_label"].strip() not in LABELS]
    if bad:
        raise SystemExit(f"unknown human labels {sorted(set(bad))}; use {LABELS}")
    keys = [k for k in human if k in judged]
    h = [human[k]["human_label"].strip() for k in keys]
    j = [judged[k]["label"] for k in keys]
    lines = ["# Judge check", "", f"Judge prompt: `{judged[keys[0]]['judge_prompt']}`" if keys else "", "",
             f"- Judge vs human: n = {len(keys)}, agreement {sum(x == y for x, y in zip(h, j)) / max(1, len(keys)):.1%}, "
             f"Cohen's kappa **{cohen_kappa(h, j):.3f}**"]
    ov = [k for k in second if k in human]
    if ov:
        a, b = [human[k]["human_label"].strip() for k in ov], [second[k]["human_label"].strip() for k in ov]
        lines.append(f"- Human vs human: n = {len(ov)}, agreement {sum(x == y for x, y in zip(a, b)) / len(ov):.1%}, "
                     f"Cohen's kappa **{cohen_kappa(a, b):.3f}**")
    lines += ["", "Confusion table (rows: human, columns: judge):", "",
              "| human \\ judge | " + " | ".join(LABELS) + " | recall |", "|---|" + "---|" * (len(LABELS) + 1)]
    conf = Counter(zip(h, j))
    for x in LABELS:
        tot = sum(conf[(x, y)] for y in LABELS)
        lines.append(f"| {x} | " + " | ".join(str(conf[(x, y)]) for y in LABELS)
                     + f" | {conf[(x, x)] / tot:.0%} |" if tot else f"| {x} | " + " | ".join("0" for _ in LABELS) + " | – |")
    prec = []
    for y in LABELS:
        tot = sum(conf[(x, y)] for x in LABELS)
        prec.append(f"{conf[(y, y)] / tot:.0%}" if tot else "–")
    lines.append("| precision | " + " | ".join(prec) + " | |")
    dest = CHECK / "report.md"
    dest.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {dest}")
    return dest


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("phase", choices=["run", "sample", "check"])
    ap.add_argument("--responses", help="data/responses/<name>.jsonl (phase run)")
    ap.add_argument("--prompts", default=str(PROMPTS.relative_to(ROOT)))
    ap.add_argument("--base-url", default=None)
    ap.add_argument("--n", type=int, default=200)
    a = ap.parse_args(argv)
    prompts = Path(a.prompts) if Path(a.prompts).is_absolute() else ROOT / a.prompts
    if a.phase == "run":
        if not a.responses:
            ap.error("--responses is required for phase run")
        resp = Path(a.responses) if Path(a.responses).is_absolute() else ROOT / a.responses
        run(resp, prompts, a.base_url)
    elif a.phase == "sample":
        sample(n=a.n, prompts_path=prompts)
    else:
        check()


if __name__ == "__main__":
    main()

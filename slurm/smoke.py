"""Smoke test for a Slurm build job: run as the `smoke` stage of slurm/build_dataset.sbatch.

Checks, without touching the LLM cache:
  1. the vLLM server answers a structured-output (JSON schema) request with the build's
     generator settings (temperature, extra_body), and the reply parses as JSON;
  2. the same with 24 parallel requests (the build's concurrency), to time throughput;
  3. the pinned NLI checkpoint loads and scores one pair.
"""
from __future__ import annotations

import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from openai import OpenAI  # noqa: E402

from src.utils import load_config  # noqa: E402

cfg = load_config()["generator"]
model = os.environ.get("GENERATOR_MODEL") or cfg["model"]
client = OpenAI(base_url=os.environ.get("GENERATOR_BASE_URL") or cfg["base_url"], api_key="x")
schema = {
    "type": "object",
    "properties": {"question": {"type": "string"}, "answer": {"type": "string"}, "ok": {"type": "boolean"}},
    "required": ["question", "answer", "ok"],
    "additionalProperties": False,
}


def ask(topic: str) -> tuple[str, float, dict]:
    t = time.time()
    r = client.chat.completions.create(
        model=model,
        messages=[{"role": "system", "content": "Reply with JSON only."},
                  {"role": "user", "content": f"Write one short factual question about {topic} and its answer."}],
        temperature=cfg["temperature"], max_tokens=200, extra_body=cfg.get("extra_body"),
        response_format={"type": "json_schema", "json_schema": {"name": "out", "schema": schema, "strict": True}},
    )
    text = r.choices[0].message.content or ""
    return text, time.time() - t, {"finish": r.choices[0].finish_reason, "usage": r.usage.model_dump()}


text, dt, meta = ask("the capital of Australia")
print(f"[smoke] single call {dt:.1f}s {meta}\n[smoke] raw: {text!r}")
json.loads(text)
print("[smoke] JSON parses: OK")

topics = ["rivers", "chemistry", "basketball", "painting", "volcanoes", "presidents", "music", "physics"] * 3
t = time.time()
with ThreadPoolExecutor(max_workers=cfg.get("concurrency", 24)) as ex:
    outs = list(ex.map(ask, topics))
bad = [o[0] for o in outs if not o[0].strip().startswith("{")]
for o in outs:
    json.loads(o[0])
toks = sum(o[2]["usage"]["completion_tokens"] for o in outs)
print(f"[smoke] {len(outs)} parallel calls in {time.time() - t:.1f}s, {toks} completion tokens, bad={len(bad)}")
print("[smoke] sample:", outs[0][0])

from src.build.nli import get_nli  # noqa: E402

nli = get_nli()
p = nli.probs([("Canberra is the capital of Australia.", "Australia's capital is Canberra.")])[0]
print(f"[smoke] NLI on {nli.device}: P(entail)={p}")
assert p > 0.5
print("[smoke] all checks passed")

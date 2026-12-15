"""Run the factorial conflict prompts through one configured model.

The experimental interventions are already encoded in each prompt's ``messages``. This
module sends those messages unchanged through the cached OpenAI-compatible client.
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
from pathlib import Path

from src.dataset import load_prompts
from src.llm.client import LLMClient
from src.probe.label import strip_reasoning
from src.probe.parametric import load_models, model_cfg, template_kwargs
from src.schema import GridResponse, PromptRecord
from src.utils import ROOT, write_jsonl

OUT = ROOT / "data" / "responses"


def select_smoke_items(prompts: list[PromptRecord], n_items: int | None) -> list[PromptRecord]:
    """Select items round-robin by subset and retain every condition for each item."""
    if n_items is None:
        return prompts
    if n_items < 1:
        raise ValueError("--smoke-items must be at least 1")

    subset_order: list[str] = []
    by_subset: dict[str, list[str]] = {}
    seen: set[str] = set()
    for prompt in prompts:
        if prompt.subset not in by_subset:
            subset_order.append(prompt.subset)
            by_subset[prompt.subset] = []
        if prompt.item_id not in seen:
            by_subset[prompt.subset].append(prompt.item_id)
            seen.add(prompt.item_id)

    target = min(n_items, len(seen))
    positions = {subset: 0 for subset in subset_order}
    selected: set[str] = set()
    while len(selected) < target:
        for subset in subset_order:
            pos = positions[subset]
            if pos < len(by_subset[subset]):
                selected.add(by_subset[subset][pos])
                positions[subset] += 1
                if len(selected) == target:
                    break
    return [prompt for prompt in prompts if prompt.item_id in selected]


def decoding(model: dict, reference_date: str) -> dict:
    return {
        "temperature": 0.0,
        "max_tokens": model["max_tokens"],
        "thinking": bool(model.get("thinking")),
        "chat_template_kwargs": template_kwargs(model, reference_date),
        "server": "vLLM, --generation-config vllm",
    }


def run_grid(
    slug: str,
    prompts_path: Path,
    base_url: str | None = None,
    *,
    smoke_items: int | None = None,
    output_path: Path | None = None,
) -> Path:
    config, model = load_models(), model_cfg(slug)
    prompts = select_smoke_items(load_prompts(prompts_path), smoke_items)
    if not prompts:
        raise SystemExit(f"no prompts found in {prompts_path}")

    reference_dates = {prompt.reference_date for prompt in prompts}
    if len(reference_dates) != 1:
        raise ValueError(f"expected one reference date, found {sorted(reference_dates)}")
    reference_date = next(iter(reference_dates))
    probe_config = config["probe"]
    client = LLMClient(
        model=model["hf_id"],
        base_url=base_url or os.environ.get("GRID_BASE_URL", "http://127.0.0.1:8000/v1"),
        extra_body={"chat_template_kwargs": template_kwargs(model, reference_date)},
        max_tokens=model["max_tokens"],
        temperature=0.0,
        # GRID_CONCURRENCY raises parallel requests (not part of the cache key)
        concurrency=int(os.environ.get("GRID_CONCURRENCY") or probe_config.get("concurrency", 32)),
        request_timeout_s=probe_config.get("request_timeout_s", 1800),
    )

    def call(prompt: PromptRecord):
        messages = [message.model_dump() for message in prompt.messages]
        return client.complete(messages, tag=f"grid_{slug}_{prompt.prompt_version}")

    results = client.map(call, prompts, desc=f"grid {slug}")
    run_date = dt.date.today().isoformat()
    decode_config = decoding(model, reference_date)
    public_rows, raw_rows = [], []
    for prompt, result in zip(prompts, results):
        finish = result.usage.get("finish_reason")
        response, think_cut = strip_reasoning(result.text)
        record = GridResponse(
            prompt_id=prompt.prompt_id,
            model=slug,
            revision=model["revision"],
            decoding=decode_config,
            response=response,
            truncated= think_cut or finish == "length",
            finish_reason=finish,
            run_date=run_date,
            prompt_version=prompt.prompt_version,
        ).model_dump(mode="json")
        public_rows.append(record)
        raw_rows.append({
            **record,
            "raw_response": result.text,
            "cache_key": result.key,
            "cached": result.cached,
            "usage": result.usage,
        })
    missing = sum(row["finish_reason"] is None for row in public_rows)
    if missing:
        raise SystemExit(f"{missing} responses have no finish_reason; LLMClient must copy "
                         "choices[0].finish_reason into usage")
    
    versions = {p.prompt_version for p in prompts}
    if len(versions) != 1:
        raise ValueError(f"mixed prompt versions: {sorted(versions)}")
    version = versions.pop()
    vsuffix = "" if version == "v1" else f".{version}"
    
    suffix = f".smoke-{smoke_items}" if smoke_items is not None else ""
    destination = output_path or OUT / f"{slug}{vsuffix}{suffix}.jsonl"
    raw_destination = destination.parent / "raw" / destination.name
    write_jsonl(destination, public_rows)
    write_jsonl(raw_destination, raw_rows)
    print(
        f"wrote {destination}: {len(public_rows)} responses, "
        f"{sum(row['truncated'] for row in public_rows)} truncated; {client.stats}"
    )
    print(f"wrote raw responses to {raw_destination}")
    return destination


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--model", required=True, help="slug from configs/models.yaml")
    parser.add_argument("--prompts", default="data/final/v1/prompts.jsonl")
    parser.add_argument("--base-url", default=None)
    parser.add_argument("--smoke-items", type=int, default=None,
                        help="run every condition for N items balanced across subsets")
    parser.add_argument("--output", default=None)
    args = parser.parse_args(argv)

    prompts_path = Path(args.prompts)
    if not prompts_path.is_absolute():
        prompts_path = ROOT / prompts_path
    output_path = Path(args.output) if args.output else None
    if output_path is not None and not output_path.is_absolute():
        output_path = ROOT / output_path
    run_grid(args.model, prompts_path, args.base_url,
             smoke_items=args.smoke_items, output_path=output_path)


if __name__ == "__main__":
    main()

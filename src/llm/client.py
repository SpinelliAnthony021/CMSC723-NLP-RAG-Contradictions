"""One provider-agnostic LLM client for every build step (DATASET_BUILD.md Section 11).

* Talks to any OpenAI-compatible chat endpoint: a vLLM server (local or Slurm), or a free
  hosted endpoint. Team decision 2026-12-01: open-weights generator, no paid API.
* Disk cache keyed by sha256(model, messages, params): reruns cost nothing and are
  deterministic. `LLM_OFFLINE=1` forbids cache misses (proves a rerun is free).
* Exponential-backoff retries on connection errors, timeouts, 429 and 5xx.
* JSONL log of every call (cache hits included) at configs `paths.llm_log`.
* Prompt templates live in prompts/<name>_<version>.txt (see `load_prompt`).
"""
from __future__ import annotations

import json
import os
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Iterable, TypeVar

from src.utils import ROOT, append_jsonl, load_config, now_iso, path, sha256_bytes

T = TypeVar("T")
R = TypeVar("R")

_LOG_LOCK = threading.Lock()
_THINK = re.compile(r"<think>.*?</think>", re.S)


class CacheMiss(RuntimeError):
    """Raised in offline mode when a call is not in the cache."""


# ---------------------------------------------------------------- prompt templates
def load_prompt(name: str, version: str = "v1") -> tuple[str, str]:
    """Read prompts/<name>_<version>.txt -> (system, user) templates.

    File format: a `### system` section and a `### user` section. Placeholders are
    written {{like_this}} so JSON braces in the prompt need no escaping.
    """
    text = (ROOT / "prompts" / f"{name}_{version}.txt").read_text(encoding="utf-8")
    m = re.match(r"\s*### system\s*\n(.*?)\n### user\s*\n(.*)\Z", text, re.S)
    if not m:
        raise ValueError(f"prompt {name}_{version}: needs '### system' then '### user' sections")
    return m.group(1).strip(), m.group(2).strip()


def render(template: str, **vars: Any) -> str:
    def sub(m: re.Match) -> str:
        k = m.group(1)
        if k not in vars:
            raise KeyError(f"missing prompt variable {k!r}")
        v = vars[k]
        return v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)

    return re.sub(r"\{\{(\w+)\}\}", sub, template)


def build_messages(name: str, version: str = "v1", **vars: Any) -> list[dict[str, str]]:
    sys_t, user_t = load_prompt(name, version)
    return [{"role": "system", "content": render(sys_t, **vars)}, {"role": "user", "content": render(user_t, **vars)}]


# ---------------------------------------------------------------- results
@dataclass
class LLMResult:
    text: str
    cached: bool
    key: str
    model: str
    usage: dict[str, Any] = field(default_factory=dict)
    data: Any = None          # parsed JSON when requested
    error: str | None = None  # JSON parse error, if any


def parse_json(text: str) -> Any:
    """Parse a JSON object from model output (tolerates think tags and code fences)."""
    t = _THINK.sub("", text).strip()
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", t.strip(), flags=re.S)
    try:
        return json.loads(t)
    except json.JSONDecodeError:
        start, end = t.find("{"), t.rfind("}")
        if start >= 0 and end > start:
            return json.loads(t[start : end + 1])
        raise


# ---------------------------------------------------------------- client
class LLMClient:
    def __init__(self, *, model: str | None = None, base_url: str | None = None, **overrides: Any):
        cfg = dict(load_config()["generator"])
        cfg.update(overrides)
        self.cfg = cfg
        self.model = model or os.environ.get("GENERATOR_MODEL") or cfg["model"]
        self.base_url = base_url or os.environ.get("GENERATOR_BASE_URL") or cfg["base_url"]
        self.api_key = os.environ.get(cfg.get("api_key_env", "GENERATOR_API_KEY")) or "EMPTY"
        self.cache_dir = path("llm_cache")
        self.log_path = path("llm_log")
        self.offline = os.environ.get("LLM_OFFLINE") == "1"
        self._client = None
        self.stats = {"calls": 0, "cache_hits": 0, "api_calls": 0, "errors": 0}

    # -- plumbing -------------------------------------------------------------
    @property
    def client(self):
        if self._client is None:
            from openai import OpenAI  # imported lazily so cached reruns need no server

            self._client = OpenAI(
                base_url=self.base_url, api_key=self.api_key,
                timeout=self.cfg.get("request_timeout_s", 300), max_retries=0,
            )
        return self._client

    def _params(self, json_schema: dict | None, **params: Any) -> dict[str, Any]:
        p = {
            "temperature": self.cfg.get("temperature", 0.0),
            "max_tokens": self.cfg.get("max_tokens", 1200),
        }
        if self.cfg.get("extra_body"):
            p["extra_body"] = self.cfg["extra_body"]
        p.update(params)
        if json_schema is not None:
            p["response_format"] = {
                "type": "json_schema",
                "json_schema": {"name": "output", "schema": json_schema, "strict": True},
            }
        return p

    @staticmethod
    def cache_key(model: str, messages: list[dict], params: dict) -> str:
        blob = json.dumps({"model": model, "messages": messages, "params": params}, sort_keys=True, ensure_ascii=False)
        return sha256_bytes(blob.encode("utf-8"))

    def _cache_file(self, key: str) -> Path:
        return self.cache_dir / key[:2] / f"{key}.json"

    def _log(self, **row: Any) -> None:
        with _LOG_LOCK:
            append_jsonl(self.log_path, {"ts": now_iso(), **row})

    def _call_api(self, messages: list[dict], params: dict) -> tuple[str, dict]:
        """One raw API call (overridden in tests)."""
        p = dict(params)
        extra = p.pop("extra_body", None)
        resp = self.client.chat.completions.create(model=self.model, messages=messages, extra_body=extra, **p)
        choice = resp.choices[0]
        usage = resp.usage.model_dump() if resp.usage else {}
        usage["finish_reason"] = choice.finish_reason
        return choice.message.content or "", usage

    def _call_with_retries(self, messages: list[dict], params: dict) -> tuple[str, dict]:
        import openai

        retryable = (
            openai.APIConnectionError, openai.APITimeoutError, openai.RateLimitError, openai.InternalServerError,
        )
        tries = int(self.cfg.get("max_retries", 6))
        for attempt in range(tries):
            try:
                return self._call_api(messages, params)
            except retryable as e:  # noqa: PERF203
                if attempt == tries - 1:
                    raise
                delay = min(2 ** attempt, 60)
                self._log(event="retry", model=self.model, attempt=attempt + 1, delay_s=delay, error=repr(e)[:300])
                time.sleep(delay)
        raise RuntimeError("unreachable")

    # -- public API -----------------------------------------------------------
    def complete(
        self,
        messages: list[dict[str, str]],
        *,
        tag: str = "",
        json_schema: dict | None = None,
        **params: Any,
    ) -> LLMResult:
        """Chat completion with disk cache. `tag` (e.g. 'framings_v1') is only logged."""
        p = self._params(json_schema, **params)
        key = self.cache_key(self.model, messages, p)
        cf = self._cache_file(key)
        self.stats["calls"] += 1
        rec = json.loads(cf.read_text(encoding="utf-8")) if cf.exists() else None
        if rec is not None and json_schema is not None and not self.offline:
            # A cached reply that isn't valid JSON (e.g. a whitespace loop that hit max_tokens)
            # is not worth keeping: ask again and overwrite it.
            try:
                parse_json(rec["text"])
            except (json.JSONDecodeError, ValueError):
                self._log(event="recall_unparseable_cache", tag=tag, key=key, model=self.model)
                rec = None
        if rec is not None:
            self.stats["cache_hits"] += 1
            self._log(event="call", tag=tag, key=key, model=self.model, cached=True)
            res = LLMResult(rec["text"], True, key, self.model, rec.get("usage", {}))
        else:
            if self.offline:
                raise CacheMiss(f"LLM_OFFLINE=1 and no cache entry for {tag} ({key[:12]})")
            t0 = time.time()
            text, usage = self._call_with_retries(messages, p)
            self.stats["api_calls"] += 1
            cf.parent.mkdir(parents=True, exist_ok=True)
            # unique name: two threads can make the same call at once (same cache key)
            tmp = cf.with_suffix(f".{os.getpid()}.{threading.get_ident()}.tmp")
            tmp.write_text(json.dumps({
                "model": self.model, "base_url": self.base_url, "messages": messages, "params": p,
                "text": text, "usage": usage, "created": now_iso(),
            }, ensure_ascii=False), encoding="utf-8")
            tmp.replace(cf)
            self._log(event="call", tag=tag, key=key, model=self.model, cached=False,
                      latency_s=round(time.time() - t0, 2), usage=usage)
            res = LLMResult(text, False, key, self.model, usage)
        if json_schema is not None:
            try:
                res.data = parse_json(res.text)
            except (json.JSONDecodeError, ValueError) as e:
                res.error = f"json_parse: {e}"
                self.stats["errors"] += 1
        return res

    def prompt(self, name: str, version: str = "v1", *, json_schema: dict | None = None, **vars: Any) -> LLMResult:
        """Render prompts/<name>_<version>.txt with vars and call the model."""
        return self.complete(build_messages(name, version, **vars), tag=f"{name}_{version}", json_schema=json_schema)

    def map(self, fn: Callable[[T], R], items: Iterable[T], desc: str = "") -> list[R]:
        """Run fn over items with the configured concurrency, preserving order."""
        from tqdm import tqdm

        items = list(items)
        n = int(self.cfg.get("concurrency", 8))
        with ThreadPoolExecutor(max_workers=max(1, n)) as ex:
            return list(tqdm(ex.map(fn, items), total=len(items), desc=desc, disable=not desc))

    def describe(self) -> str:
        return f"{self.model} @ {self.base_url}"

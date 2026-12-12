"""Factorial grid response generation."""
from types import SimpleNamespace

from src import generation as G
from src.dataset import load_prompts
from src.schema import GridResponse
from src.utils import read_jsonl


class StubModel:
    instances = []

    def __init__(self, model=None, base_url=None, **config):
        self.config = config
        self.stats = {"calls": 0}
        StubModel.instances.append(self)

    def map(self, fn, items, desc=""):
        return [fn(item) for item in items]

    def complete(self, messages, tag=""):
        self.stats["calls"] += 1
        assert [message["role"] for message in messages] == ["system", "user"]
        return SimpleNamespace(
            text="<think>reasoning</think>\nFinal answer.",
            usage={"finish_reason": "stop"},
            key="cache-key",
            cached=False,
        )


def test_smoke_selection_balances_subsets_and_keeps_complete_grids():
    prompts = load_prompts("data/dummy/prompts.jsonl")
    selected = G.select_smoke_items(prompts, 6)
    assert len({prompt.item_id for prompt in selected}) == 6
    assert len({prompt.subset for prompt in selected}) == 6


def test_grid_writes_public_and_raw_outputs(tmp_path, monkeypatch):
    monkeypatch.setattr(G, "LLMClient", StubModel)
    StubModel.instances = []
    destination = tmp_path / "responses" / "test.jsonl"
    G.run_grid("qwen3-8b-think", G.ROOT / "data/dummy/prompts.jsonl",
               "http://example.test/v1", smoke_items=6, output_path=destination)

    rows = read_jsonl(destination)
    raw = read_jsonl(destination.parent / "raw" / destination.name)
    assert rows and len(rows) == len(raw)
    assert all(row["response"] == "Final answer." for row in rows)
    assert all(GridResponse.model_validate(row) for row in rows)
    assert all(row["raw_response"].startswith("<think>") for row in raw)
    assert StubModel.instances[0].config["temperature"] == 0.0

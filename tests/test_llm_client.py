import json

import pytest

from src.llm import client as llm


@pytest.fixture
def fake(tmp_path, monkeypatch):
    c = llm.LLMClient(model="fake-model", base_url="http://localhost:0/v1")
    c.cache_dir = tmp_path / "cache"
    c.log_path = tmp_path / "log.jsonl"
    calls = []

    def _call_api(messages, params):
        calls.append(messages)
        return json.dumps({"echo": messages[-1]["content"]}), {"prompt_tokens": 3, "completion_tokens": 2}

    monkeypatch.setattr(c, "_call_api", _call_api)
    c._calls = calls
    return c


def test_cache_hit_makes_no_second_call(fake):
    msgs = [{"role": "user", "content": "hi"}]
    r1 = fake.complete(msgs, json_schema={"type": "object"})
    r2 = fake.complete(msgs, json_schema={"type": "object"})
    assert len(fake._calls) == 1 and not r1.cached and r2.cached
    assert r2.data == {"echo": "hi"}
    log = [json.loads(line) for line in fake.log_path.read_text().splitlines()]
    assert [row["cached"] for row in log] == [False, True]


def test_key_depends_on_model_messages_params():
    m = [{"role": "user", "content": "x"}]
    k = llm.LLMClient.cache_key
    assert k("a", m, {"t": 0}) == k("a", m, {"t": 0})
    assert k("a", m, {"t": 0}) != k("b", m, {"t": 0})
    assert k("a", m, {"t": 0}) != k("a", m, {"t": 1})


def test_offline_mode_refuses_misses(fake, monkeypatch):
    fake.offline = True
    with pytest.raises(llm.CacheMiss):
        fake.complete([{"role": "user", "content": "new"}])


def test_parse_json_tolerates_think_and_fences():
    assert llm.parse_json('<think>\n</think>\n```json\n{"a": 1}\n```') == {"a": 1}
    assert llm.parse_json('Sure: {"a": [1, 2]} done') == {"a": [1, 2]}


def test_render_and_missing_var():
    assert llm.render("Q: {{q}} {\"k\": 1}", q="why?") == 'Q: why? {"k": 1}'
    with pytest.raises(KeyError):
        llm.render("{{nope}}")


def test_unparseable_cached_json_is_recalled(fake):
    msgs = [{"role": "user", "content": "loop"}]
    replies = iter(['{"a": 1' + " \n" * 50, '{"a": 2}'])
    fake._call_api = lambda m, p: (next(replies), {})
    r1 = fake.complete(msgs, json_schema={"type": "object"})
    assert r1.error and r1.data is None
    r2 = fake.complete(msgs, json_schema={"type": "object"})
    assert not r2.cached and r2.data == {"a": 2}
    assert fake.complete(msgs, json_schema={"type": "object"}).cached  # now a good cache entry

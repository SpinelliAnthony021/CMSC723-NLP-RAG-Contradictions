from src.build.generate import select
from src.utils import ROOT, path


def _c(i, sub="stable", src="freshqa"):
    return {"item_id": f"{sub}-{i:03d}", "subset": sub, "source": src}


def test_build_run_dir_redirects_outputs_only(monkeypatch, tmp_path):
    monkeypatch.setenv("BUILD_RUN_DIR", str(tmp_path / "run"))
    assert path("interim") == (tmp_path / "run" / "interim").resolve()
    assert path("final") == (tmp_path / "run" / "final").resolve()
    assert path("llm_log") == (tmp_path / "run" / "logs" / "llm_calls.jsonl").resolve()
    assert path("raw") == ROOT / "data" / "raw"            # sources stay shared
    assert path("llm_cache") == ROOT / "data" / "cache" / "llm"  # so does the cache


def test_select_prefers_listed_items_then_seeded_order():
    pool = [_c(i) for i in range(30)]
    base = [c["item_id"] for c in select(pool, 10, 723)]
    prefer = ["stable-029", "stable-028", "missing-id"]
    got = [c["item_id"] for c in select(pool, 10, 723, prefer)]
    assert set(got[:2]) == {"stable-029", "stable-028"}
    assert got[2:] == [i for i in base if i not in prefer][:8]
    assert [c["item_id"] for c in select(pool, 10, 723, None)] == base  # default unchanged


def test_natural_fp_mix_is_seventy_thirty_and_keeps_preference():
    pool = [_c(i, "natural_fp", "freshqa") for i in range(20)] + \
           [{"item_id": f"natural_fp-crp{i:03d}", "subset": "natural_fp", "source": "crepe"} for i in range(20)]
    mix = {"natural_fp": {"freshqa": 7, "crepe": 3}}
    sel = select(pool, 10, 723, None, mix)
    assert [c["source"] for c in sel].count("freshqa") == 7
    assert [c["source"][0] for c in sel] == list("fcffcffcff")
    prefer = ["natural_fp-crp005", "natural_fp-crp006", "natural_fp-crp007", "natural_fp-crp008"]
    sel = select(pool, 10, 723, prefer, mix)
    crepe = [c["item_id"] for c in sel if c["source"] == "crepe"]
    assert len(crepe) == 3 and set(crepe) <= set(prefer)   # preference applies inside the 30% share

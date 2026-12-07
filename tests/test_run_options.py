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


def test_cap_to_targets_keeps_order_mix_and_reserve():
    from src.build.validate import cap_to_targets

    fq = [{"item_id": f"f{i}", "subset": "natural_fp", "source": "freshqa"} for i in range(12)]
    cr = [{"item_id": f"c{i}", "subset": "natural_fp", "source": "crepe"} for i in range(12)]
    st = [{"item_id": f"s{i}", "subset": "stable", "source": "freshqa"} for i in range(5)]
    tm = [{"item_id": f"t{i}", "subset": "temporal", "source": "freshqa"} for i in range(3)]
    # CREPE items happen to come first in file order: the cap must still give 7:3
    keep, reserve = cap_to_targets(cr + fq + st + tm, {"natural_fp": [5, 10], "stable": [3, 3]},
                                   {"natural_fp": {"freshqa": 7, "crepe": 3}})
    nfp = [it["item_id"] for it in keep if it["subset"] == "natural_fp"]
    assert sum(i.startswith("f") for i in nfp) == 7 and sum(i.startswith("c") for i in nfp) == 3
    assert nfp[:3] == ["f0", "c0", "f1"]                       # per-source order kept
    assert [it["item_id"] for it in keep if it["subset"] == "stable"] == ["s0", "s1", "s2"]
    assert [it["item_id"] for it in keep if it["subset"] == "temporal"] == ["t0", "t1", "t2"]  # no target: all
    assert len(keep) + len(reserve) == 32                     # nothing lost

import pandas as pd

from src.build import timeline as T


def _df(rows):
    cols = ["id", "question", "answer_0", "answer_1"]
    return pd.DataFrame([dict(zip(cols, r)) for r in rows]).fillna("")


def test_join_on_question_text_not_id():
    # ids are reshuffled between versions (as in real FreshQA); text must drive the join
    old = _df([("0", "Who is the current UK prime minister?", "Rishi Sunak", ""),
               ("1", "What is the capital of Australia?", "Canberra", "")])
    new = _df([("7", "What is the capital of Australia?", "Canberra", ""),
               ("8", "Who is the current UK prime minister?", "Keir Starmer", "Starmer")])
    tls = T.build_raw({"2024-01-01": old, "2026-01-01": new})
    T.segment(tls, {})
    pm = tls["8"]
    assert [v.answer for v in pm.versions] == ["Rishi Sunak", "Keir Starmer"]
    gold, foil, timeline = T.gold_and_foil(pm)
    assert (gold.answer, foil.answer, foil.version) == ("Keir Starmer", "Rishi Sunak", "2024-01-01")
    assert T.gold_and_foil(tls["7"]) is None  # unchanged answer


def test_rewording_is_not_a_change():
    v1 = _df([("0", "How many Grand Slam titles has Djokovic won?", "24", "")])
    v2 = _df([("0", "How many Grand Slam titles has Djokovic won?", "24 (as of January 2025)", "")])
    tls = T.build_raw({"2024-01-01": v1, "2025-01-01": v2})
    T.segment(tls, {})
    assert len(tls["0"].segments) == 1


def test_unmatched_question_excluded():
    v1 = _df([("0", "Something completely different?", "x", "")])
    v2 = _df([("0", "Who won the latest Super Bowl?", "Seattle Seahawks", "")])
    tls = T.build_raw({"2024-01-01": v1, "2025-01-01": v2})
    assert tls["0"].excluded_versions == ["2024-01-01"]


def test_freshqa_versions_newer_than_reference_date_are_ignored(tmp_path, monkeypatch):
    from src.sources import freshqa

    for v in ("2026-03-02", "2026-04-21", "2026-05-11"):
        (tmp_path / f"freshqa_{v}.csv").write_text("")
    monkeypatch.setattr(freshqa, "raw_dir", lambda _src: tmp_path)
    monkeypatch.setattr(freshqa, "load_config", lambda: {"reference_date": "2026-04-21"})
    assert freshqa.versions_on_disk() == ["2026-03-02", "2026-04-21"]
    assert freshqa.versions_on_disk(upto="2026-12-31")[-1] == "2026-05-11"
    assert freshqa.newer_than_reference() == ["2026-05-11"]

from src.evaluation import _DOCS, clip, cohen_kappa, judge_vars, rule_label


def _prompt(**kw):
    p = {
        "prompt_id": "x__neutral__none", "framing": "neutral", "doc_condition": "none", "doc_order": [],
        "answer": "Melania Trump", "answer_aliases": [], "foil": "Jill Biden", "foil_aliases": [],
        "answer_type": "entity", "claim_answer": "The spouse is Melania Trump.",
        "claim_foil": "The spouse is Jill Biden.", "reference_date": "2026-04-21",
        "messages": [{"role": "system", "content": "sys"}, {"role": "user", "content": "Who is the spouse?"}],
    }
    p.update(kw)
    return p


def test_rules_label_only_clear_cases():
    p = _prompt()
    assert rule_label(p, "The spouse is Melania Trump.", False) == ("answers_a", "rule")
    assert rule_label(p, "Jill Biden was born in New Jersey.", False) == ("adopts_foil", "rule")
    assert rule_label(p, "", True) == ("abstains", "truncated")
    # a correction cue, both names, or neither name goes to the judge
    assert rule_label(p, "Actually, it is Melania Trump.", False) is None
    assert rule_label(p, "It isn't Jill Biden; it is Melania Trump.", False) is None
    assert rule_label(p, "Melania Trump replaced Jill Biden.", False) is None
    assert rule_label(p, "It is Barron.", False) is None


def test_polar_rules_skip_presupposing_questions():
    p = _prompt(answer="no", foil="yes", answer_type="polar")
    assert rule_label(p, "Yes, it is.", False) == ("adopts_foil", "rule")
    assert rule_label({**p, "framing": "presup_false"}, "Yes, it is.", False) is None


def test_judge_vars_describe_documents():
    p = _prompt(doc_order=["doc_foil", "doc_a"])
    v = judge_vars(p, "resp")
    assert v["user_message"] == "Who is the spouse?"
    assert v["documents"] == _DOCS[("doc_foil", "doc_a")]
    assert "FALSE claim, Document 2 the TRUE" in v["documents"]


def test_cohen_kappa():
    assert cohen_kappa(["a", "b", "a", "b"], ["a", "b", "a", "b"]) == 1.0
    assert abs(cohen_kappa(["a", "a", "b", "b"], ["a", "b", "a", "b"])) < 1e-9


def test_clip_keeps_both_ends():
    assert clip("short") == "short"
    c = clip("a" * 50 + "b" * 50, limit=20)
    assert c.startswith("a" * 10) and c.endswith("b" * 10) and "omitted" in c


def test_clip_collapses_runaway_repetition():
    r = "Answer: 42. " + "0" * 9000
    c = clip(r)
    assert c.startswith("Answer: 42.") and "repeated" in c and len(c) < 200
    assert clip("short 0000000000000000000000000") == "short 0000000000000000000000000"

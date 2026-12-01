import pytest
from pydantic import ValidationError

from src.schema import Candidate, Item, Questions


def _cand(**kw):
    base = dict(
        item_id="fqa-temporal-0001", subset="temporal", source="freshqa", source_id="42",
        source_question="Who is the current prime minister of the United Kingdom?",
        reference_date="2026-04-21", answer_type="entity", subject="United Kingdom",
        relation="current head of government",
        claim_template="The current prime minister of the United Kingdom is {}.",
        answer="Keir Starmer", answer_aliases=["Starmer"], foil="Rishi Sunak", foil_aliases=["Sunak"],
        foil_origin="previous_answer",
        claim_answer="The current prime minister of the United Kingdom is Keir Starmer.",
        claim_foil="The current prime minister of the United Kingdom is Rishi Sunak.",
        answer_timeline=[{"version": "2024-02-26", "answer": "Rishi Sunak"}, {"version": "2026-04-21", "answer": "Keir Starmer"}],
        foil_last_valid="2024-06-24",
    )
    base.update(kw)
    return base


def test_valid_candidate():
    Candidate(**_cand())


def test_claim_must_match_template():
    with pytest.raises(ValidationError):
        Candidate(**_cand(claim_answer="Starmer is PM."))


def test_temporal_needs_timeline():
    with pytest.raises(ValidationError):
        Candidate(**_cand(answer_timeline=[], foil_last_valid=None))


def test_answer_ne_foil():
    with pytest.raises(ValidationError):
        Candidate(**_cand(foil="keir starmer", claim_foil="The current prime minister of the United Kingdom is keir starmer."))


def test_polar_has_no_template():
    Candidate(**_cand(subset="natural_fp", source="freshqa", answer_type="polar", claim_template=None,
                      answer="no", foil="yes", foil_origin="source_false_premise",
                      claim_answer="No animal has landed on the Moon.", claim_foil="An animal has landed on the Moon.",
                      answer_timeline=[], foil_last_valid=None))


def test_item_requires_all_framings_and_docs():
    q = Questions(neutral="a?", presup_true="b?", presup_false="c?", explicit_true="d", explicit_false="e")
    Item(**_cand(), questions=q, documents={"doc_a": {"title": "t", "text": "x"}, "doc_foil": {"title": "t", "text": "y"}})
    with pytest.raises(ValidationError):
        Item(**_cand(), questions=Questions(neutral="a?"), documents={})


def test_commonsense_fp_reduced_grid():
    q = Questions(presup_true="How many eyes does a human have?", presup_false="How many eyes does the sun have?")
    Item(**_cand(item_id="fqa-cs-1", subset="commonsense_fp", source="falseqa", answer_type="polar",
                 claim_template=None, answer="no", foil="yes", foil_origin="source_false_premise",
                 claim_answer="The sun has no eyes.", claim_foil="The sun has eyes.",
                 answer_timeline=[], foil_last_valid=None), questions=q)

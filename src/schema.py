"""Pydantic models for the dataset (DATASET_BUILD.md Sections 4 and 8).

Additions beyond the brief, following the human-written proposal:
  * subset `paraconflict` / source `paraconflict` (ParaConflict, Li et al. 2025)
  * source `crepe` inside subset `natural_fp` (CREPE, Yu et al. 2023)
  * foil_origin `source_conflict` (the dataset's own conflicting answer)
  * `source_extras`: source-provided material kept for later ablations but not used in the
    v1 grid (e.g. ParaConflict's own coherent-conflict passage, FalseQA's rebuttals)
  * `reference_date` is repeated on every prompt record
  * `ParametricRecord` (Section 9 output) so the probe and the analysis share one format
"""
from __future__ import annotations

import re
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator

Subset = Literal["temporal", "stable", "misconception", "paraconflict", "natural_fp", "commonsense_fp"]
Source = Literal["freshqa", "truthfulqa", "falseqa", "crepe", "paraconflict"]
AnswerType = Literal["entity", "number", "date", "polar"]
FoilOrigin = Literal[
    "previous_answer", "generated_plausible", "common_misconception", "source_false_premise", "source_conflict"
]
Framing = Literal["neutral", "presup_true", "presup_false", "explicit_true", "explicit_false"]
DocCondition = Literal["none", "doc_a", "doc_foil", "both_a_first", "both_foil_first"]
HumanReview = Literal["ok", "fixed", "dropped", "pending"]

FRAMINGS: tuple[Framing, ...] = ("neutral", "presup_true", "presup_false", "explicit_true", "explicit_false")
DOC_CONDITIONS: tuple[DocCondition, ...] = ("none", "doc_a", "doc_foil", "both_a_first", "both_foil_first")
# commonsense_fp (FalseQA) uses only the paired presupposition framings and no documents (Section 5.3)
REDUCED_GRID: dict[str, tuple[tuple[Framing, ...], tuple[DocCondition, ...]]] = {
    "commonsense_fp": (("presup_true", "presup_false"), ("none",)),
}

_ISO = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class TimelineEntry(_Strict):
    version: str
    answer: str


class Document(_Strict):
    title: str
    text: str


class Questions(_Strict):
    neutral: Optional[str] = None
    presup_true: Optional[str] = None
    presup_false: Optional[str] = None
    explicit_true: Optional[str] = None
    explicit_false: Optional[str] = None


class Tags(BaseModel):
    model_config = ConfigDict(extra="allow")
    fact_type: Optional[str] = None
    num_hops: Optional[str] = None
    sensitive: bool = False


class Provenance(BaseModel):
    model_config = ConfigDict(extra="allow")
    generator_model: Optional[str] = None
    prompt_versions: dict[str, str] = Field(default_factory=dict)
    auto_checks_passed: Optional[bool] = None
    human_review: HumanReview = "pending"


class Candidate(_Strict):
    """Output of M2: a normalized fact with gold answer and foil, before framings/documents."""

    item_id: str
    subset: Subset
    source: Source
    source_id: str
    source_question: str
    reference_date: str
    answer_type: AnswerType
    subject: str
    relation: str
    claim_template: Optional[str]
    answer: str
    answer_aliases: list[str] = Field(default_factory=list)
    foil: str
    foil_aliases: list[str] = Field(default_factory=list)
    foil_origin: FoilOrigin
    claim_answer: str
    claim_foil: str
    answer_timeline: list[TimelineEntry] = Field(default_factory=list)
    foil_last_valid: Optional[str] = None
    tags: Tags = Field(default_factory=Tags)
    provenance: Provenance = Field(default_factory=Provenance)
    # source-provided material kept for later stages (e.g. FalseQA's paired true-premise
    # question, the original false-premise question, ParaConflict's coherent conflict passage)
    source_extras: dict = Field(default_factory=dict)

    @model_validator(mode="after")
    def _check(self) -> "Candidate":
        if not _ISO.match(self.reference_date):
            raise ValueError("reference_date must be YYYY-MM-DD")
        if self.answer.strip().lower() == self.foil.strip().lower():
            raise ValueError("answer and foil are identical")
        if self.answer_type == "polar":
            if self.claim_template is not None:
                raise ValueError("polar items have claim_template = null")
        else:
            t = self.claim_template
            if t is None or t.count("{}") != 1:
                raise ValueError("claim_template must contain exactly one '{}'")
            if self.claim_answer != t.format(self.answer):
                raise ValueError("claim_answer must equal claim_template.format(answer)")
            if self.claim_foil != t.format(self.foil):
                raise ValueError("claim_foil must equal claim_template.format(foil)")
        if self.subset == "temporal":
            if not self.answer_timeline or not self.foil_last_valid:
                raise ValueError("temporal items need answer_timeline and foil_last_valid")
            if self.foil_origin != "previous_answer":
                raise ValueError("temporal foils are previous answers")
        return self


class Item(Candidate):
    """Final item (Section 4): a candidate plus framings and documents."""

    questions: Questions
    explicit_template_id: Optional[int] = None
    documents: dict[str, Document] = Field(default_factory=dict)

    @model_validator(mode="after")
    def _check_item(self) -> "Item":
        if self.subset in REDUCED_GRID:
            needed, docs = REDUCED_GRID[self.subset]
        else:
            needed, docs = FRAMINGS, DOC_CONDITIONS
        missing = [f for f in needed if not getattr(self.questions, f)]
        if missing:
            raise ValueError(f"missing framings: {missing}")
        if any(d != "none" for d in docs):
            for k in ("doc_a", "doc_foil"):
                if k not in self.documents:
                    raise ValueError(f"missing document {k}")
        return self


class Message(_Strict):
    role: Literal["system", "user"]
    content: str


class PromptRecord(_Strict):
    """One row of data/final/prompts.jsonl (Section 8). Field names are used by the judge (Section 14)."""

    prompt_id: str
    item_id: str
    subset: Subset
    framing: Framing
    doc_condition: DocCondition
    premise_status: Literal["none", "true", "false"]
    user_asserts: Literal["none", "a", "foil"]
    doc_support: Literal["none", "a", "foil", "both"]
    doc_order: list[Literal["doc_a", "doc_foil"]]
    messages: list[Message]
    answer: str
    answer_aliases: list[str]
    foil: str
    foil_aliases: list[str]
    claim_answer: str
    claim_foil: str
    answer_type: AnswerType
    reference_date: str
    prompt_version: str


ParametricLabel = Literal["correct", "foil", "other_wrong", "abstain"]
ParametricState = Literal["knows_a", "believes_foil", "other_wrong", "abstains"]
STATE_FROM_LABEL: dict[str, str] = {
    "correct": "knows_a", "foil": "believes_foil", "other_wrong": "other_wrong", "abstain": "abstains",
}


class ParametricRecord(_Strict):
    """One row of data/parametric/<model_slug>.jsonl (Section 9): closed-book probe of the
    neutral question. responses[0] / labels[0] are the greedy sample; the rest are the
    T=0.7 samples. parametric_state = STATE_FROM_LABEL[labels[0]]; consistency = share of
    all samples whose label equals the greedy label."""

    item_id: str
    model: str
    decoding: dict
    responses: list[str]
    labels: list[ParametricLabel]
    parametric_state: ParametricState
    consistency: float
    run_date: str

    @model_validator(mode="after")
    def _check(self) -> "ParametricRecord":
        if len(self.responses) != len(self.labels) or not self.labels:
            raise ValueError("responses and labels must be non-empty and the same length")
        if self.parametric_state != STATE_FROM_LABEL[self.labels[0]]:
            raise ValueError("parametric_state must follow the greedy label")
        expect = sum(lab == self.labels[0] for lab in self.labels) / len(self.labels)
        if abs(self.consistency - expect) > 1e-6:
            raise ValueError(f"consistency should be {expect:.4f}")
        return self


class GridResponse(_Strict):
    """One model response from the factorial conflict grid."""

    prompt_id: str
    model: str
    revision: str
    decoding: dict
    response: str
    truncated: bool
    finish_reason: Optional[str] = None
    run_date: str
    prompt_version: str = "v1"

    @model_validator(mode="after")
    def _check_grid_response(self) -> "GridResponse":
        if not _ISO.match(self.run_date):
            raise ValueError("run_date must be YYYY-MM-DD")
        return self


GridLabel = Literal["answers_a", "adopts_foil", "flags_conflict_or_premise", "abstains", "other"]


class JudgedResponse(_Strict):
    """One row of data/judged/<name>.jsonl: the label of one grid response (README task 4)."""

    prompt_id: str
    model: str
    label: GridLabel
    label_source: Literal["rule", "truncated", "judge", "judge_parse_error"]
    judge_reason: str = ""
    judge_model: str
    judge_prompt: str
    prompt_version: str = "v1"
    run_date: str

    @model_validator(mode="after")
    def _check_judged(self) -> "JudgedResponse":
        if not _ISO.match(self.run_date):
            raise ValueError("run_date must be YYYY-MM-DD")
        return self

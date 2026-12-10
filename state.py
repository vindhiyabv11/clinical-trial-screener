import re
from typing import Literal, Optional, TypedDict

from pydantic import BaseModel, Field

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class ExtractedFacts(BaseModel):
    design: Literal["randomised_trial", "non_randomised", "animal_or_lab", "review_or_other", "unclear"]
    total_sample_size: Optional[int] = Field(default=None, description="Total participants, or null if not stated")
    population_match: Literal["yes", "no", "unclear"] = "unclear"
    treatment_match: Literal["yes", "no", "unclear"] = "unclear"
    outcome_match: Literal["yes", "no", "unclear"] = "unclear"
    match_note: str = Field(default="", description="One short sentence explaining any 'no' or 'unclear'")
    supporting_quote: str = Field(default="", description="Exact short quote copied from the abstract")


class StudyDetail(BaseModel):
    record_id: str
    population: str
    intervention_and_comparator: str
    sample_size: str
    outcome: str
    result_as_reported: str


class Summary(BaseModel):
    studies: list[StudyDetail]
    synthetic_synthesis: str
    real_synthesis: str
    limitations: str


class CriticVerdict(BaseModel):
    approved: bool
    issues: list[str] = Field(default_factory=list)
    revision_instructions: str = ""


class PubMedQuery(BaseModel):
    query: str


class GraphState(TypedDict, total=False):
    question: str
    recipient: str
    subject: str
    search_date: str
    pubmed_query: str
    records: list[dict]
    search_errors: list[str]
    decisions: list[dict]
    summary: dict
    critic_verdict: dict
    draft_count: int
    human_feedback: str
    human_rounds: int
    human_action: str
    report: str
    approved_hash: str
    delivery: dict
    errors: list[str]
    status: str


def validate_input(question: str, recipient: str) -> list[str]:
    problems = []
    q = (question or "").strip()
    if len(q) < 15:
        problems.append("Question is too short or ambiguous (min 15 characters). "
                        "Mention the population, treatment and outcome.")
    if len(q) > 500:
        problems.append("Question is too long (max 500 characters).")
    if not EMAIL_RE.match((recipient or "").strip()):
        problems.append("Recipient is not a valid email address.")
    return problems
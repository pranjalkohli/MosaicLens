from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

Decision = Literal["allow", "warn", "block"]
Sensitivity = Literal["public", "internal", "confidential", "restricted"]


def text(max_length: int, lower: bool = False):
    """A trimmed, non-empty string with a length limit."""
    return Annotated[str, StringConstraints(
        strip_whitespace=True, min_length=1,
        max_length=max_length, to_lower=lower,
    )]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid")  # reject unknown fields


class Output(BaseModel):
    model_config = ConfigDict(from_attributes=True)  # read SQLAlchemy objects


# ---------- Prompt check (used by the frontend) ----------
class PromptCheckRequest(Input):
    employee_id: text(64)
    session_id: text(64)
    masked_prompt: text(5000)
    confirm: bool = False  # employee chose "Send anyway"


class PromptCheckResponse(BaseModel):
    decision: Decision
    risk_score: float
    warning: str = ""
    safer_prompt: str = ""
    events: list[str] = []
    ai_response: str = ""


# ---------- Facts ----------
class EntityIn(Input):
    name: text(200, lower=True)
    entity_type: text(50, lower=True)


class FactIn(Input):
    subject: EntityIn
    predicate: text(100, lower=True)
    object_entity: EntityIn
    confidence: float = Field(1.0, ge=0, le=1)
    sensitivity: Sensitivity = "internal"


class FactsCreate(Input):
    submission_id: int
    facts: list[FactIn] = Field(min_length=1, max_length=50)


class EntityOut(Output):
    name: str
    entity_type: str


class FactOut(Output):
    id: int
    subject: EntityOut
    predicate: str
    object_entity: EntityOut
    confidence: float
    sensitivity: Sensitivity
    created_at: datetime


# ---------- Risk assessments ----------
class RiskAssessmentCreate(Input):
    submission_id: int
    target_id: int | None = None
    score: float = Field(ge=0, le=100)
    decision: Decision
    attacker_inference: text(2000)
    is_public: bool = False
    fact_ids: list[int] = Field(min_length=1)


class RiskAssessmentOut(Output):
    id: int
    score: float
    decision: Decision
    attacker_inference: str
    is_public: bool
    facts: list[FactOut]


# ---------- Alerts (used by the dashboard) ----------
class Clue(BaseModel):
    fact: str
    employee_id: str
    time: datetime


class AlertOut(BaseModel):
    id: int
    time: datetime
    risk_score: float
    decision: Decision
    inferred_secret: str
    clues: list[Clue]


# ---------- Knowledge graph (used by the dashboard) ----------
class GraphNode(BaseModel):
    id: str
    isNew: bool


class GraphEdge(BaseModel):
    source: str
    target: str
    isNew: bool


class GraphOut(BaseModel):
    nodes: list[GraphNode]
    edges: list[GraphEdge]

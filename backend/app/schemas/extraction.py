from datetime import datetime
from enum import StrEnum
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field


class ExtractedItemType(StrEnum):
    TASK = "task"
    DECISION = "decision"
    RISK = "risk"
    REQUIREMENT = "requirement"


class TaskVerificationMethod(StrEnum):
    GITHUB = "github"
    JIRA = "jira"
    MANUAL = "manual"


class RiskSeverity(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class RequirementPriority(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    MUST_HAVE = "must_have"


class ExtractionMetadata(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_segment_ids: list[int] = Field(
        min_length=1,
        description="Transcript segment IDs used as evidence for this extraction.",
    )
    evidence_quote: str = Field(
        min_length=1,
        description="Short transcript quote supporting the extraction.",
    )
    confidence_score: float = Field(ge=0.0, le=1.0)
    needs_manager_review: bool
    review_reason: str | None = Field(
        default=None,
        description="Required when owner, deadline, impact, or scope is ambiguous.",
    )


class BaseExtraction(BaseModel):
    model_config = ConfigDict(extra="forbid")

    content: str = Field(min_length=1)
    metadata: ExtractionMetadata


class TaskExtraction(BaseExtraction):
    type: Literal[ExtractedItemType.TASK] = ExtractedItemType.TASK
    owner_name: str | None = Field(
        default=None,
        description="Person accountable for the task. Null only when ambiguous.",
    )
    owner_email: str | None = Field(
        default=None,
        description="Owner email if known from attendees or employee records.",
    )
    deadline: datetime | None = Field(
        default=None,
        description="Deadline inferred from the meeting. Null only when ambiguous.",
    )
    verification_method: TaskVerificationMethod
    verification_query: str = Field(
        min_length=1,
        description="Concrete evidence to look for, such as a Jira key, GitHub branch, PR text, or manual acceptance criteria.",
    )


class DecisionExtraction(BaseExtraction):
    type: Literal[ExtractedItemType.DECISION] = ExtractedItemType.DECISION
    decided_by: list[str] = Field(default_factory=list)
    effective_date: datetime | None = None
    rationale: str | None = None


class RiskExtraction(BaseExtraction):
    type: Literal[ExtractedItemType.RISK] = ExtractedItemType.RISK
    owner_name: str | None = None
    severity: RiskSeverity
    mitigation: str | None = None
    deadline: datetime | None = None


class RequirementExtraction(BaseExtraction):
    type: Literal[ExtractedItemType.REQUIREMENT] = ExtractedItemType.REQUIREMENT
    owner_name: str | None = None
    priority: RequirementPriority
    acceptance_criteria: list[str] = Field(default_factory=list)
    deadline: datetime | None = None


ExtractionItem = Annotated[
    TaskExtraction | DecisionExtraction | RiskExtraction | RequirementExtraction,
    Field(discriminator="type"),
]


class ExtractionBatch(BaseModel):
    model_config = ConfigDict(extra="forbid")

    meeting_id: int
    transcript_segment_count: int = Field(ge=1)
    items: list[ExtractionItem] = Field(default_factory=list)


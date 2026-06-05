from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class TranscriptSegmentCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    speaker: str = Field(min_length=1, max_length=255)
    content: str = Field(min_length=1)
    timestamp: Decimal = Field(ge=0)


class TranscriptIngestionResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    meeting_id: int
    segment_count: int = Field(ge=0)
    language: str | None = None
    diarization_enabled: bool


from pydantic import BaseModel, ConfigDict, Field


class MeetingAudioIngestionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    audio_file_path: str = Field(min_length=1)


class MeetingAudioIngestionQueued(BaseModel):
    model_config = ConfigDict(extra="forbid")

    meeting_id: int
    task_id: str
    status: str


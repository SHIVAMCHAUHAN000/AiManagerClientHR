from pydantic import BaseModel, ConfigDict


class DecisionEngineQueued(BaseModel):
    model_config = ConfigDict(extra="forbid")

    meeting_id: int
    task_id: str
    status: str


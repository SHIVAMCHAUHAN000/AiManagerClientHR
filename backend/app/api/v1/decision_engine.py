from fastapi import APIRouter, status

from app.schemas.decision_engine import DecisionEngineQueued
from app.tasks.decision_engine import extract_action_items_task

router = APIRouter(prefix="/meetings", tags=["decision-engine"])


@router.post(
    "/{meeting_id}/extract-action-items",
    response_model=DecisionEngineQueued,
    status_code=status.HTTP_202_ACCEPTED,
)
def queue_decision_engine_extraction(meeting_id: int) -> DecisionEngineQueued:
    task = extract_action_items_task.delay(meeting_id)
    return DecisionEngineQueued(meeting_id=meeting_id, task_id=task.id, status="queued")


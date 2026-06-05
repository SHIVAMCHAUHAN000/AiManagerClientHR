from fastapi import APIRouter, status

from app.schemas.ingestion import MeetingAudioIngestionQueued, MeetingAudioIngestionRequest
from app.tasks.ingestion import process_meeting_audio

router = APIRouter(prefix="/meetings", tags=["ingestion"])


@router.post(
    "/{meeting_id}/ingest-audio",
    response_model=MeetingAudioIngestionQueued,
    status_code=status.HTTP_202_ACCEPTED,
)
def queue_audio_ingestion(
    meeting_id: int,
    payload: MeetingAudioIngestionRequest,
) -> MeetingAudioIngestionQueued:
    task = process_meeting_audio.delay(meeting_id, payload.audio_file_path)
    return MeetingAudioIngestionQueued(
        meeting_id=meeting_id,
        task_id=task.id,
        status="queued",
    )


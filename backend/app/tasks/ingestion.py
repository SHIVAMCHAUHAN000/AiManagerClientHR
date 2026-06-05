import logging

from celery import Task

from app.core.celery_app import celery_app
from app.db.session import SessionLocal
from app.repositories.meetings import (
    get_meeting_or_raise,
    mark_meeting_completed,
    mark_meeting_failed,
    mark_meeting_processing,
)
from app.repositories.transcripts import replace_transcript_segments
from app.schemas.transcript import TranscriptIngestionResult
from app.services.whisperx_ingestion import transcribe_audio

logger = logging.getLogger(__name__)


@celery_app.task(
    bind=True,
    name="ingestion.process_meeting_audio",
    autoretry_for=(ConnectionError,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3},
)
def process_meeting_audio(
    self: Task,
    meeting_id: int,
    audio_file_path: str,
) -> dict[str, int | str | bool | None]:
    logger.info("Starting audio ingestion for meeting_id=%s", meeting_id)

    db = SessionLocal()
    try:
        meeting = get_meeting_or_raise(db, meeting_id)
        mark_meeting_processing(db, meeting)
        db.commit()

        segments, raw_transcript, language, diarization_enabled = transcribe_audio(audio_file_path)

        replace_transcript_segments(db, meeting_id, segments)
        mark_meeting_completed(db, meeting, raw_transcript)
        db.commit()

        result = TranscriptIngestionResult(
            meeting_id=meeting_id,
            segment_count=len(segments),
            language=language,
            diarization_enabled=diarization_enabled,
        )
        logger.info(
            "Completed audio ingestion for meeting_id=%s segment_count=%s",
            meeting_id,
            len(segments),
        )
        return result.model_dump()
    except Exception:
        db.rollback()
        mark_meeting_failed(db, meeting_id)
        logger.exception("Audio ingestion failed for meeting_id=%s", meeting_id)
        raise
    finally:
        db.close()


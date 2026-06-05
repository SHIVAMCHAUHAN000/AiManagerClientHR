import logging

from celery import Task

from app.core.celery_app import celery_app
from app.db.session import SessionLocal
from app.repositories.action_items import replace_pending_extracted_action_items
from app.services.decision_engine import extract_action_items_for_meeting

logger = logging.getLogger(__name__)


@celery_app.task(
    bind=True,
    name="decision_engine.extract_action_items",
    autoretry_for=(ConnectionError,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3},
)
def extract_action_items_task(self: Task, meeting_id: int) -> dict[str, int]:
    logger.info("Starting Decision Engine extraction for meeting_id=%s", meeting_id)

    db = SessionLocal()
    try:
        extraction = extract_action_items_for_meeting(db, meeting_id)
        action_items = replace_pending_extracted_action_items(db, extraction)
        db.commit()

        logger.info(
            "Completed Decision Engine extraction for meeting_id=%s item_count=%s",
            meeting_id,
            len(action_items),
        )
        return {
            "meeting_id": meeting_id,
            "extracted_item_count": len(extraction.items),
            "persisted_action_item_count": len(action_items),
        }
    except Exception:
        db.rollback()
        logger.exception("Decision Engine extraction failed for meeting_id=%s", meeting_id)
        raise
    finally:
        db.close()

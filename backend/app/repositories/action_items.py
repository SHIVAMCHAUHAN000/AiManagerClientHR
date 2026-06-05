from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.models.action_item import ActionItem, ActionItemStatus, ActionItemType
from app.models.employee import Employee
from app.schemas.extraction import (
    DecisionExtraction,
    ExtractionBatch,
    RequirementExtraction,
    RiskExtraction,
    TaskExtraction,
)


def replace_pending_extracted_action_items(
    db: Session,
    extraction: ExtractionBatch,
) -> list[ActionItem]:
    db.execute(
        delete(ActionItem).where(
            ActionItem.meeting_id == extraction.meeting_id,
            ActionItem.status == ActionItemStatus.PENDING_APPROVAL,
        )
    )

    rows = [_build_action_item(db, extraction.meeting_id, item) for item in extraction.items]
    db.add_all(rows)
    db.flush()
    return rows


def _build_action_item(
    db: Session,
    meeting_id: int,
    item: TaskExtraction | DecisionExtraction | RiskExtraction | RequirementExtraction,
) -> ActionItem:
    owner_id = _resolve_owner_id(db, getattr(item, "owner_email", None), getattr(item, "owner_name", None))
    deadline = getattr(item, "deadline", None)

    return ActionItem(
        meeting_id=meeting_id,
        type=ActionItemType(item.type.value),
        content=item.content,
        owner_id=owner_id,
        deadline=deadline,
        status=ActionItemStatus.PENDING_APPROVAL,
        confidence_score=item.metadata.confidence_score,
    )


def _resolve_owner_id(db: Session, owner_email: str | None, owner_name: str | None) -> int | None:
    if owner_email:
        employee = db.query(Employee).filter(Employee.email == owner_email).one_or_none()
        if employee is not None:
            return employee.id

    if owner_name:
        employee = db.query(Employee).filter(Employee.name.ilike(owner_name)).one_or_none()
        if employee is not None:
            return employee.id

    return None


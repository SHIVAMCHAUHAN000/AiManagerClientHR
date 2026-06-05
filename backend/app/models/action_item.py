from datetime import datetime
from enum import StrEnum

from sqlalchemy import DateTime, Enum, Float, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.db.base import Base
from app.models.enum_values import enum_values


class ActionItemType(StrEnum):
    TASK = "task"
    DECISION = "decision"
    RISK = "risk"
    REQUIREMENT = "requirement"


class ActionItemStatus(StrEnum):
    PENDING_APPROVAL = "pending_approval"
    APPROVED = "approved"
    REJECTED = "rejected"
    COMPLETED = "completed"
    VERIFIED = "verified"


class ActionItem(Base):
    __tablename__ = "action_items"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    meeting_id: Mapped[int] = mapped_column(ForeignKey("meetings.id", ondelete="CASCADE"), index=True)
    type: Mapped[ActionItemType] = mapped_column(
        Enum(ActionItemType, name="action_item_type", values_callable=enum_values),
        nullable=False,
        index=True,
    )
    content: Mapped[str] = mapped_column(Text, nullable=False)
    owner_id: Mapped[int | None] = mapped_column(ForeignKey("employees.id", ondelete="SET NULL"))
    deadline: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    status: Mapped[ActionItemStatus] = mapped_column(
        Enum(ActionItemStatus, name="action_item_status", values_callable=enum_values),
        nullable=False,
        default=ActionItemStatus.PENDING_APPROVAL,
        index=True,
    )
    confidence_score: Mapped[float] = mapped_column(Float, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    meeting = relationship("Meeting", back_populates="action_items")
    owner = relationship("Employee", back_populates="action_items")
    verification_logs = relationship(
        "VerificationLog", back_populates="action_item", cascade="all, delete-orphan"
    )
    escalation_logs = relationship(
        "EscalationLog", back_populates="action_item", cascade="all, delete-orphan"
    )

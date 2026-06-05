from datetime import datetime
from enum import StrEnum

from sqlalchemy import DateTime, Enum, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.db.base import Base
from app.models.enum_values import enum_values


class EscalationChannel(StrEnum):
    TELEGRAM = "telegram"
    EMAIL = "email"
    SLACK = "slack"


class EscalationLog(Base):
    __tablename__ = "escalation_logs"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    action_item_id: Mapped[int] = mapped_column(
        ForeignKey("action_items.id", ondelete="CASCADE"), index=True
    )
    escalation_level: Mapped[int] = mapped_column(Integer, nullable=False)
    channel: Mapped[EscalationChannel] = mapped_column(
        Enum(EscalationChannel, name="escalation_channel", values_callable=enum_values),
        nullable=False,
    )
    sent_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    action_item = relationship("ActionItem", back_populates="escalation_logs")

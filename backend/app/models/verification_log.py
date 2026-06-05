from datetime import datetime
from enum import StrEnum

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.db.base import Base
from app.models.enum_values import enum_values


class VerificationSource(StrEnum):
    GITHUB = "github"
    JIRA = "jira"
    MANUAL = "manual"


class VerificationLog(Base):
    __tablename__ = "verification_logs"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    action_item_id: Mapped[int] = mapped_column(
        ForeignKey("action_items.id", ondelete="CASCADE"), index=True
    )
    claim_status: Mapped[str] = mapped_column(String(100), nullable=False)
    verification_source: Mapped[VerificationSource] = mapped_column(
        Enum(VerificationSource, name="verification_source", values_callable=enum_values),
        nullable=False,
    )
    source_link: Mapped[str | None] = mapped_column(Text)
    verified: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    action_item = relationship("ActionItem", back_populates="verification_logs")

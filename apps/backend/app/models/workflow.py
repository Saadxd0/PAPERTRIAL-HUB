from datetime import datetime, timezone

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base
from app.models.document import DocumentStatus


class WorkflowTransition(Base):
    __tablename__ = "workflow_transitions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    document_id: Mapped[int] = mapped_column(Integer, ForeignKey("documents.id"), nullable=False, index=True)
    performed_by_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    from_status: Mapped[DocumentStatus] = mapped_column(Enum(DocumentStatus), nullable=False)
    to_status: Mapped[DocumentStatus] = mapped_column(Enum(DocumentStatus), nullable=False)
    comment: Mapped[str] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    document = relationship("Document", back_populates="workflow_transitions")
    performed_by = relationship("User")

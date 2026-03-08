from datetime import datetime
from typing import Optional

from pydantic import BaseModel

from app.models.document import DocumentStatus
from app.schemas.user import UserPublic


class WorkflowTransitionRequest(BaseModel):
    to_status: DocumentStatus
    comment: Optional[str] = None


class WorkflowTransitionResponse(BaseModel):
    id: int
    document_id: int
    from_status: DocumentStatus
    to_status: DocumentStatus
    comment: Optional[str] = None
    performed_by: UserPublic
    created_at: datetime

    model_config = {"from_attributes": True}

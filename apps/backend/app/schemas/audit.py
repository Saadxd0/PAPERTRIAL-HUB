from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel

from app.models.audit_log import AuditAction
from app.schemas.user import UserPublic


class AuditLogResponse(BaseModel):
    id: int
    action: AuditAction
    user: Optional[UserPublic] = None
    document_id: Optional[int] = None
    resource_type: Optional[str] = None
    resource_id: Optional[str] = None
    description: str
    metadata: Dict[str, Any]
    ip_address: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class PaginatedAuditLogs(BaseModel):
    items: List[AuditLogResponse]
    total: int
    page: int
    page_size: int

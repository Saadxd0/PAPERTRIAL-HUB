from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import CurrentUser, require_roles
from app.db.session import get_db
from app.models.audit_log import AuditAction
from app.models.user import User, UserRole
from app.schemas.audit import AuditLogResponse, PaginatedAuditLogs
from app.services.audit_service import get_audit_logs

router = APIRouter(prefix="/audit", tags=["Audit Logs"])


@router.get("", response_model=PaginatedAuditLogs)
async def list_audit_logs(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN, UserRole.APPROVER, UserRole.REVIEWER)),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    user_id: Optional[int] = None,
    document_id: Optional[int] = None,
    action: Optional[AuditAction] = None,
):
    logs, total = await get_audit_logs(
        db, page=page, page_size=page_size,
        user_id=user_id, document_id=document_id, action=action,
    )
    return PaginatedAuditLogs(items=logs, total=total, page=page, page_size=page_size)

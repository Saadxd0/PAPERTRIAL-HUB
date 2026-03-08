from datetime import datetime, timezone
from typing import Dict, List, Set, Tuple

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.document import Document, DocumentStatus
from app.models.user import User, UserRole
from app.models.workflow import WorkflowTransition

# State machine: {from_status: {role: allowed_to_statuses}}
ALLOWED_TRANSITIONS: Dict[DocumentStatus, Dict[UserRole, List[DocumentStatus]]] = {
    DocumentStatus.DRAFT: {
        UserRole.EMPLOYEE: [DocumentStatus.SUBMITTED],
        UserRole.ADMIN: [DocumentStatus.SUBMITTED, DocumentStatus.ARCHIVED],
    },
    DocumentStatus.SUBMITTED: {
        UserRole.REVIEWER: [DocumentStatus.UNDER_REVIEW],
        UserRole.APPROVER: [DocumentStatus.UNDER_REVIEW, DocumentStatus.APPROVED, DocumentStatus.REJECTED],
        UserRole.ADMIN: [DocumentStatus.UNDER_REVIEW, DocumentStatus.APPROVED, DocumentStatus.REJECTED, DocumentStatus.ARCHIVED, DocumentStatus.DRAFT],
    },
    DocumentStatus.UNDER_REVIEW: {
        UserRole.REVIEWER: [DocumentStatus.SUBMITTED],
        UserRole.APPROVER: [DocumentStatus.APPROVED, DocumentStatus.REJECTED],
        UserRole.ADMIN: [DocumentStatus.APPROVED, DocumentStatus.REJECTED, DocumentStatus.SUBMITTED, DocumentStatus.ARCHIVED],
    },
    DocumentStatus.APPROVED: {
        UserRole.ADMIN: [DocumentStatus.ARCHIVED],
    },
    DocumentStatus.REJECTED: {
        UserRole.EMPLOYEE: [DocumentStatus.DRAFT],
        UserRole.ADMIN: [DocumentStatus.DRAFT, DocumentStatus.ARCHIVED],
    },
    DocumentStatus.ARCHIVED: {
        UserRole.ADMIN: [DocumentStatus.DRAFT],
    },
}


def get_allowed_transitions(current_status: DocumentStatus, role: UserRole) -> List[DocumentStatus]:
    return ALLOWED_TRANSITIONS.get(current_status, {}).get(role, [])


def can_transition(current_status: DocumentStatus, target_status: DocumentStatus, role: UserRole) -> bool:
    allowed = get_allowed_transitions(current_status, role)
    return target_status in allowed


async def transition_document(
    db: AsyncSession,
    document: Document,
    to_status: DocumentStatus,
    performed_by: User,
    comment: str = None,
) -> Tuple[Document, WorkflowTransition]:
    if not can_transition(document.status, to_status, performed_by.role):
        raise ValueError(
            f"Role '{performed_by.role.value}' cannot transition document from "
            f"'{document.status.value}' to '{to_status.value}'"
        )

    from_status = document.status
    now = datetime.now(timezone.utc)

    # Update document status and timestamps
    document.status = to_status
    if to_status == DocumentStatus.SUBMITTED:
        document.submitted_at = now
    elif to_status == DocumentStatus.UNDER_REVIEW:
        document.reviewed_at = now
    elif to_status in (DocumentStatus.APPROVED, DocumentStatus.REJECTED):
        document.approved_at = now

    # Create transition record
    transition = WorkflowTransition(
        document_id=document.id,
        performed_by_id=performed_by.id,
        from_status=from_status,
        to_status=to_status,
        comment=comment,
    )
    db.add(transition)
    await db.flush()
    await db.refresh(transition, ["performed_by"])

    return document, transition


async def get_document_history(db: AsyncSession, document_id: int) -> list[WorkflowTransition]:
    result = await db.execute(
        select(WorkflowTransition)
        .options(selectinload(WorkflowTransition.performed_by))
        .where(WorkflowTransition.document_id == document_id)
        .order_by(WorkflowTransition.created_at.asc())
    )
    return list(result.scalars().all())

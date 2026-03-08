from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import CurrentUser
from app.db.session import get_db
from app.models.audit_log import AuditAction
from app.models.document import DocumentStatus
from app.models.notification import NotificationType
from app.schemas.workflow import WorkflowTransitionRequest, WorkflowTransitionResponse
from app.services.audit_service import create_audit_log
from app.services.document_service import get_document
from app.services.notification_service import create_notification
from app.services.workflow_service import (
    get_allowed_transitions,
    get_document_history,
    transition_document,
)
from app.utils.metrics import workflow_transitions_total

router = APIRouter(prefix="/documents/{document_id}/workflow", tags=["Workflow"])


@router.get("/history", response_model=List[WorkflowTransitionResponse])
async def get_history(
    document_id: int,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    document = await get_document(db, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    return await get_document_history(db, document_id)


@router.get("/allowed-transitions")
async def get_transitions(
    document_id: int,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    document = await get_document(db, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    allowed = get_allowed_transitions(document.status, current_user.role)
    return {
        "current_status": document.status,
        "allowed_transitions": [t.value for t in allowed],
        "role": current_user.role.value,
    }


@router.post("/transition", response_model=WorkflowTransitionResponse)
async def perform_transition(
    document_id: int,
    transition_data: WorkflowTransitionRequest,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    document = await get_document(db, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    try:
        document, transition = await transition_document(
            db, document, transition_data.to_status, current_user, transition_data.comment
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # Map status to audit action
    action_map = {
        DocumentStatus.SUBMITTED: AuditAction.DOCUMENT_SUBMITTED,
        DocumentStatus.APPROVED: AuditAction.DOCUMENT_APPROVED,
        DocumentStatus.REJECTED: AuditAction.DOCUMENT_REJECTED,
        DocumentStatus.ARCHIVED: AuditAction.DOCUMENT_ARCHIVED,
    }
    audit_action = action_map.get(transition_data.to_status, AuditAction.STATUS_CHANGED)

    await create_audit_log(
        db, audit_action,
        f"Document '{document.title}' status changed to '{transition_data.to_status.value}'",
        user_id=current_user.id, document_id=document.id,
        metadata={
            "from_status": transition.from_status.value,
            "to_status": transition.to_status.value,
            "comment": transition_data.comment,
        },
    )

    workflow_transitions_total.labels(
        from_status=transition.from_status.value,
        to_status=transition.to_status.value,
    ).inc()

    # Notify document owner of status change
    notif_map = {
        DocumentStatus.APPROVED: (NotificationType.DOCUMENT_APPROVED, "Document Approved", f"Your document '{document.title}' has been approved."),
        DocumentStatus.REJECTED: (NotificationType.DOCUMENT_REJECTED, "Document Rejected", f"Your document '{document.title}' has been rejected."),
        DocumentStatus.UNDER_REVIEW: (NotificationType.REVIEW_REQUESTED, "Document Under Review", f"Your document '{document.title}' is now under review."),
    }

    if transition_data.to_status in notif_map and document.owner_id != current_user.id:
        notif_type, title, msg = notif_map[transition_data.to_status]
        await create_notification(db, document.owner_id, notif_type, title, msg, document_id=document.id)

    return transition

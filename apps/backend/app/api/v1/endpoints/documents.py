from typing import Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import CurrentUser, require_roles
from app.db.session import get_db
from app.models.audit_log import AuditAction
from app.models.document import DocumentStatus, DocumentType, Priority
from app.models.user import User, UserRole
from app.schemas.document import DocumentAssign, DocumentCreate, DocumentListResponse, DocumentResponse, DocumentUpdate, PaginatedDocuments
from app.services.audit_service import create_audit_log
from app.services.document_service import (
    assign_document,
    create_document,
    get_dashboard_stats,
    get_document,
    get_document_download_url,
    list_documents,
    update_document,
)
from app.services.notification_service import create_notification
from app.models.notification import NotificationType
from app.utils.metrics import documents_total

router = APIRouter(prefix="/documents", tags=["Documents"])


@router.post("", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
    title: str = Form(...),
    document_type: DocumentType = Form(...),
    priority: Priority = Form(Priority.MEDIUM),
    department: Optional[str] = Form(None),
    description: Optional[str] = Form(None),
    tags: Optional[str] = Form(None),
    file: UploadFile = File(...),
):
    tag_list = [t.strip() for t in tags.split(",")] if tags else []
    doc_data = DocumentCreate(
        title=title,
        document_type=document_type,
        priority=priority,
        department=department,
        description=description,
        tags=tag_list,
    )
    try:
        document = await create_document(db, doc_data, file, current_user.id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    await create_audit_log(
        db, AuditAction.DOCUMENT_CREATED, f"Document '{document.title}' uploaded",
        user_id=current_user.id, document_id=document.id,
        metadata={"document_type": document.document_type.value, "file_size": document.file_size},
    )

    # Trigger async metadata extraction (lazy import avoids circular dep)
    from app.worker.tasks import extract_document_metadata
    extract_document_metadata.delay(document.id)

    documents_total.labels(
        document_type=document.document_type.value,
        department=document.department or "unknown"
    ).inc()

    return document


@router.get("", response_model=PaginatedDocuments)
async def list_all_documents(
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[DocumentStatus] = None,
    document_type: Optional[DocumentType] = None,
    priority: Optional[Priority] = None,
    department: Optional[str] = None,
    search: Optional[str] = None,
    my_documents: bool = False,
):
    owner_id = current_user.id if (my_documents or current_user.role == UserRole.EMPLOYEE) else None

    documents, total = await list_documents(
        db, page=page, page_size=page_size,
        owner_id=owner_id, status=status,
        document_type=document_type, priority=priority,
        department=department, search=search,
    )

    return PaginatedDocuments(
        items=documents,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
    )


@router.get("/stats")
async def get_stats(
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
    my_documents: bool = False,
):
    user_id = current_user.id if (my_documents or current_user.role == UserRole.EMPLOYEE) else None
    return await get_dashboard_stats(db, user_id=user_id)


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document_detail(
    document_id: int,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    document = await get_document(db, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    # Employees can only see their own documents
    if current_user.role == UserRole.EMPLOYEE and document.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")

    return document


@router.patch("/{document_id}", response_model=DocumentResponse)
async def update_document_detail(
    document_id: int,
    update_data: DocumentUpdate,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    document = await get_document(db, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    if current_user.role == UserRole.EMPLOYEE and document.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")

    if document.status not in (DocumentStatus.DRAFT, DocumentStatus.REJECTED):
        if current_user.role != UserRole.ADMIN:
            raise HTTPException(status_code=400, detail="Document cannot be edited in its current status")

    document = await update_document(db, document, update_data)
    await create_audit_log(
        db, AuditAction.DOCUMENT_UPDATED, f"Document '{document.title}' updated",
        user_id=current_user.id, document_id=document.id,
    )
    return document


@router.get("/{document_id}/download")
async def download_document(
    document_id: int,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    document = await get_document(db, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    if current_user.role == UserRole.EMPLOYEE and document.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")

    url = await get_document_download_url(document)
    await create_audit_log(
        db, AuditAction.DOCUMENT_DOWNLOADED, f"Document '{document.title}' downloaded",
        user_id=current_user.id, document_id=document.id,
    )
    return {"download_url": url, "file_name": document.file_name, "expires_in": 3600}


@router.post("/{document_id}/assign", response_model=DocumentResponse)
async def assign_document_endpoint(
    document_id: int,
    assignment: DocumentAssign,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN, UserRole.APPROVER)),
):
    document = await get_document(db, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    document = await assign_document(db, document, assignment.reviewer_id, assignment.approver_id)

    await create_audit_log(
        db, AuditAction.DOCUMENT_ASSIGNED, f"Document '{document.title}' assigned",
        user_id=current_user.id, document_id=document.id,
        metadata={"reviewer_id": assignment.reviewer_id, "approver_id": assignment.approver_id},
    )

    # Notify assignees
    if assignment.reviewer_id:
        await create_notification(
            db, assignment.reviewer_id, NotificationType.DOCUMENT_ASSIGNED,
            "Document Assigned for Review",
            f"Document '{document.title}' has been assigned to you for review.",
            document_id=document.id,
        )
    if assignment.approver_id:
        await create_notification(
            db, assignment.approver_id, NotificationType.DOCUMENT_ASSIGNED,
            "Document Assigned for Approval",
            f"Document '{document.title}' has been assigned to you for approval.",
            document_id=document.id,
        )

    return document

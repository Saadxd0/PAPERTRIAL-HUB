import os
from typing import List, Optional

from fastapi import UploadFile
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.config import settings
from app.models.document import Document, DocumentStatus, DocumentType, Priority
from app.models.user import UserRole
from app.schemas.document import DocumentCreate, DocumentUpdate
from app.utils.minio_client import minio_client


async def get_document(db: AsyncSession, document_id: int) -> Optional[Document]:
    result = await db.execute(
        select(Document)
        .options(
            selectinload(Document.owner),
            selectinload(Document.assigned_reviewer),
            selectinload(Document.assigned_approver),
        )
        .where(Document.id == document_id)
    )
    return result.scalar_one_or_none()


async def list_documents(
    db: AsyncSession,
    page: int = 1,
    page_size: int = 20,
    owner_id: Optional[int] = None,
    status: Optional[DocumentStatus] = None,
    document_type: Optional[DocumentType] = None,
    priority: Optional[Priority] = None,
    department: Optional[str] = None,
    search: Optional[str] = None,
    assigned_reviewer_id: Optional[int] = None,
    assigned_approver_id: Optional[int] = None,
) -> tuple[list[Document], int]:
    query = select(Document).options(
        selectinload(Document.owner),
        selectinload(Document.assigned_reviewer),
        selectinload(Document.assigned_approver),
    )

    if owner_id:
        query = query.where(Document.owner_id == owner_id)
    if status:
        query = query.where(Document.status == status)
    if document_type:
        query = query.where(Document.document_type == document_type)
    if priority:
        query = query.where(Document.priority == priority)
    if department:
        query = query.where(Document.department == department)
    if search:
        query = query.where(
            or_(Document.title.ilike(f"%{search}%"), Document.description.ilike(f"%{search}%"))
        )
    if assigned_reviewer_id:
        query = query.where(Document.assigned_reviewer_id == assigned_reviewer_id)
    if assigned_approver_id:
        query = query.where(Document.assigned_approver_id == assigned_approver_id)

    count_result = await db.execute(select(func.count()).select_from(query.subquery()))
    total = count_result.scalar_one()

    query = query.order_by(Document.updated_at.desc()).offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    documents = list(result.scalars().all())

    return documents, total


async def create_document(
    db: AsyncSession,
    doc_data: DocumentCreate,
    file: UploadFile,
    owner_id: int,
) -> Document:
    # Validate extension
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in settings.ALLOWED_EXTENSIONS:
        raise ValueError(f"File type {ext} is not allowed")

    # Read file content
    content = await file.read()
    file_size = len(content)

    if file_size > settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024:
        raise ValueError(f"File exceeds maximum size of {settings.MAX_UPLOAD_SIZE_MB}MB")

    # Upload to MinIO
    object_key = minio_client.upload_file(
        bucket=settings.MINIO_BUCKET_NAME,
        file_content=content,
        file_name=file.filename,
        content_type=file.content_type or "application/octet-stream",
    )

    document = Document(
        title=doc_data.title,
        document_type=doc_data.document_type,
        priority=doc_data.priority,
        department=doc_data.department,
        description=doc_data.description,
        tags=doc_data.tags,
        file_name=file.filename,
        file_path=object_key,
        file_size=file_size,
        file_type=ext.lstrip("."),
        minio_bucket=settings.MINIO_BUCKET_NAME,
        minio_object_key=object_key,
        owner_id=owner_id,
    )
    db.add(document)
    await db.flush()
    await db.refresh(document, ["owner", "assigned_reviewer", "assigned_approver"])
    return document


async def update_document(db: AsyncSession, document: Document, update_data: DocumentUpdate) -> Document:
    for field, value in update_data.model_dump(exclude_unset=True).items():
        setattr(document, field, value)
    await db.flush()
    await db.refresh(document, ["owner", "assigned_reviewer", "assigned_approver"])
    return document


async def get_document_download_url(document: Document, expires: int = 3600) -> str:
    return minio_client.get_presigned_url(
        bucket=document.minio_bucket,
        object_key=document.minio_object_key,
        expires=expires,
    )


async def assign_document(
    db: AsyncSession,
    document: Document,
    reviewer_id: Optional[int] = None,
    approver_id: Optional[int] = None,
) -> Document:
    if reviewer_id is not None:
        document.assigned_reviewer_id = reviewer_id
    if approver_id is not None:
        document.assigned_approver_id = approver_id
    await db.flush()
    await db.refresh(document, ["owner", "assigned_reviewer", "assigned_approver"])
    return document


async def get_dashboard_stats(db: AsyncSession, user_id: Optional[int] = None) -> dict:
    base = select(func.count(Document.id))
    if user_id:
        base = base.where(Document.owner_id == user_id)

    total = (await db.execute(base)).scalar_one()

    stats = {}
    for status in DocumentStatus:
        q = select(func.count(Document.id)).where(Document.status == status)
        if user_id:
            q = q.where(Document.owner_id == user_id)
        stats[status.value] = (await db.execute(q)).scalar_one()

    return {"total": total, "by_status": stats}

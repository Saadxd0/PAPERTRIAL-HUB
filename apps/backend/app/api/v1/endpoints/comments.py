from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.dependencies import CurrentUser
from app.db.session import get_db
from app.models.audit_log import AuditAction
from app.models.comment import Comment
from app.models.user import UserRole
from app.schemas.comment import CommentCreate, CommentResponse
from app.services.audit_service import create_audit_log
from app.services.document_service import get_document

router = APIRouter(prefix="/documents/{document_id}/comments", tags=["Comments"])


@router.get("", response_model=List[CommentResponse])
async def list_comments(
    document_id: int,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    document = await get_document(db, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    query = (
        select(Comment)
        .options(selectinload(Comment.author))
        .where(Comment.document_id == document_id)
        .order_by(Comment.created_at.asc())
    )

    # Non-admin/reviewer can only see non-internal comments
    if current_user.role == UserRole.EMPLOYEE:
        query = query.where(Comment.is_internal == False)  # noqa

    result = await db.execute(query)
    return list(result.scalars().all())


@router.post("", response_model=CommentResponse, status_code=201)
async def add_comment(
    document_id: int,
    comment_data: CommentCreate,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    document = await get_document(db, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    # Only reviewers/approvers/admins can post internal comments
    if comment_data.is_internal and current_user.role == UserRole.EMPLOYEE:
        raise HTTPException(status_code=403, detail="Employees cannot post internal comments")

    comment = Comment(
        document_id=document_id,
        author_id=current_user.id,
        content=comment_data.content,
        comment_type=comment_data.comment_type,
        is_internal=comment_data.is_internal,
    )
    db.add(comment)
    await db.flush()
    await db.refresh(comment, ["author"])

    await create_audit_log(
        db, AuditAction.COMMENT_ADDED, f"Comment added to document {document_id}",
        user_id=current_user.id, document_id=document_id,
    )

    return comment

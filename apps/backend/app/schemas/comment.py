from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from app.models.comment import CommentType
from app.schemas.user import UserPublic


class CommentCreate(BaseModel):
    content: str = Field(..., min_length=1, max_length=5000)
    comment_type: CommentType = CommentType.COMMENT
    is_internal: bool = False


class CommentResponse(BaseModel):
    id: int
    document_id: int
    comment_type: CommentType
    content: str
    is_internal: bool
    author: UserPublic
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}

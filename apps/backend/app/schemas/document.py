from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field

from app.models.document import DocumentStatus, DocumentType, Priority
from app.schemas.user import UserPublic


class DocumentCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=500)
    document_type: DocumentType
    priority: Priority = Priority.MEDIUM
    department: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = None
    tags: List[str] = Field(default_factory=list)


class DocumentUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=500)
    priority: Optional[Priority] = None
    department: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = None
    tags: Optional[List[str]] = None


class DocumentAssign(BaseModel):
    reviewer_id: Optional[int] = None
    approver_id: Optional[int] = None


class DocumentResponse(BaseModel):
    id: int
    title: str
    document_type: DocumentType
    status: DocumentStatus
    priority: Priority
    department: Optional[str] = None
    description: Optional[str] = None
    tags: List[str]
    file_name: str
    file_size: int
    file_type: str
    extracted_metadata: Dict[str, Any]
    metadata_extracted: bool
    owner: UserPublic
    assigned_reviewer: Optional[UserPublic] = None
    assigned_approver: Optional[UserPublic] = None
    created_at: datetime
    updated_at: datetime
    submitted_at: Optional[datetime] = None
    reviewed_at: Optional[datetime] = None
    approved_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class DocumentListResponse(BaseModel):
    id: int
    title: str
    document_type: DocumentType
    status: DocumentStatus
    priority: Priority
    department: Optional[str] = None
    file_name: str
    file_size: int
    owner: UserPublic
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class PaginatedDocuments(BaseModel):
    items: List[DocumentListResponse]
    total: int
    page: int
    page_size: int
    total_pages: int

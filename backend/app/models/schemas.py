"""
Pydantic schemas for API request/response validation.
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


# ===== Enums =====

class AnnotationType(str, Enum):
    HIGHLIGHT = "highlight"
    NOTE = "note"
    BOOKMARK = "bookmark"


class MessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


# ===== Paper Schemas =====

class PaperBase(BaseModel):
    """Base schema for paper data."""
    filename: str
    title: Optional[str] = None
    authors: Optional[str] = None
    abstract: Optional[str] = None


class PaperCreate(PaperBase):
    """Schema for creating a new paper."""
    content: str
    metadata: Optional[Dict[str, Any]] = None
    file_path: str


class PaperResponse(PaperBase):
    """Schema for paper API responses."""
    id: str
    content: str
    metadata: Optional[Dict[str, Any]] = None
    file_path: str
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class PaperSummary(BaseModel):
    """Lightweight schema for paper listings."""
    id: str
    filename: str
    title: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# ===== Annotation Schemas =====

class AnnotationBase(BaseModel):
    """Base schema for annotation data."""
    type: AnnotationType
    selected_text: Optional[str] = None
    note_content: Optional[str] = None
    page_number: Optional[int] = None
    position: Optional[str] = None  # JSON string
    color: Optional[str] = "#FFFF00"


class AnnotationCreate(AnnotationBase):
    """Schema for creating a new annotation."""
    paper_id: str


class AnnotationUpdate(BaseModel):
    """Schema for updating an existing annotation."""
    note_content: Optional[str] = None
    color: Optional[str] = None


class AnnotationResponse(AnnotationBase):
    """Schema for annotation API responses."""
    id: str
    paper_id: str
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ===== Chat Schemas =====

class ChatSessionBase(BaseModel):
    """Base schema for chat session data."""
    title: str = "New Chat"


class ChatSessionCreate(ChatSessionBase):
    """Schema for creating a new chat session."""
    paper_id: str


class ChatSessionUpdate(BaseModel):
    """Schema for updating a chat session."""
    title: Optional[str] = None
    is_active: Optional[bool] = None


class ChatSessionResponse(ChatSessionBase):
    """Schema for chat session API responses."""
    id: str
    paper_id: str
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ChatMessageBase(BaseModel):
    """Base schema for chat message data."""
    content: str


class ChatMessageCreate(ChatMessageBase):
    """Schema for creating a new chat message."""
    session_id: str
    role: MessageRole = MessageRole.USER


class ChatMessageResponse(ChatMessageBase):
    """Schema for chat message API responses."""
    id: str
    session_id: str
    role: MessageRole
    context_used: Optional[str] = None
    metadata: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class ChatRequest(BaseModel):
    """Schema for chat API requests."""
    session_id: str
    message: str
    include_annotations: bool = True


class ChatResponse(BaseModel):
    """Schema for chat API responses."""
    message: ChatMessageResponse
    response: ChatMessageResponse


# ===== Upload Schemas =====

class UploadResponse(BaseModel):
    """Schema for upload API response."""
    paper: PaperResponse
    message: str = "Paper uploaded and processed successfully"


# ===== Error Schemas =====

class ErrorResponse(BaseModel):
    """Schema for error responses."""
    error: str
    detail: Optional[str] = None
    status_code: int


# ===== Status Schema =====

class StatusResponse(BaseModel):
    """Schema for status/health check."""
    status: str = "ok"
    version: str
    ollama_available: bool

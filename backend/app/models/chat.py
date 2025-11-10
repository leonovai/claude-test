"""
Chat models for storing chat sessions and messages.
"""
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Enum, Boolean
from sqlalchemy.sql import func
from datetime import datetime
import enum
from .database import Base


class MessageRole(str, enum.Enum):
    """Role of the message sender."""
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class ChatSession(Base):
    """
    Represents a chat session/tab associated with a paper.

    Users can have multiple chat sessions for different topics
    or questions about the same paper.

    Attributes:
        id: Unique identifier
        paper_id: Reference to the paper being discussed
        title: User-provided or auto-generated session title
        is_active: Whether this session is currently active
        created_at: Timestamp of creation
        updated_at: Timestamp of last update
    """

    __tablename__ = "chat_sessions"

    id = Column(String, primary_key=True, index=True)
    paper_id = Column(String, ForeignKey("papers.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String, nullable=False, default="New Chat")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<ChatSession(id={self.id}, title={self.title}, paper_id={self.paper_id})>"


class ChatMessage(Base):
    """
    Represents a single message in a chat session.

    Messages can be from the user, assistant (LLM), or system.

    Attributes:
        id: Unique identifier
        session_id: Reference to the chat session
        role: Who sent the message (user/assistant/system)
        content: The message content
        context_used: Annotations/context that were included (JSON)
        metadata: Additional metadata (model used, tokens, etc.)
        created_at: Timestamp of creation
    """

    __tablename__ = "chat_messages"

    id = Column(String, primary_key=True, index=True)
    session_id = Column(String, ForeignKey("chat_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    role = Column(Enum(MessageRole), nullable=False)
    content = Column(Text, nullable=False)
    context_used = Column(Text, nullable=True)  # JSON string of context/annotations used
    metadata = Column(Text, nullable=True)  # JSON string with additional info
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    def __repr__(self):
        return f"<ChatMessage(id={self.id}, role={self.role}, session_id={self.session_id})>"

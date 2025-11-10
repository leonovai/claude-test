"""
Annotation model for storing user highlights and notes on papers.
"""
from sqlalchemy import Column, String, Text, DateTime, Integer, ForeignKey, Enum
from sqlalchemy.sql import func
from datetime import datetime
import enum
from .database import Base


class AnnotationType(str, enum.Enum):
    """Types of annotations users can create."""
    HIGHLIGHT = "highlight"
    NOTE = "note"
    BOOKMARK = "bookmark"


class Annotation(Base):
    """
    Represents a user annotation on a paper.

    Annotations can be highlights, notes, or bookmarks.
    They store the selected text, position, and user comments.

    Attributes:
        id: Unique identifier
        paper_id: Reference to the paper
        type: Type of annotation (highlight, note, bookmark)
        selected_text: The text that was selected/highlighted
        note_content: User's note/comment on the selection
        page_number: Page number where annotation appears
        position: JSON storing exact position data (coordinates, etc.)
        color: Color code for highlight (optional)
        created_at: Timestamp of creation
        updated_at: Timestamp of last update
    """

    __tablename__ = "annotations"

    id = Column(String, primary_key=True, index=True)
    paper_id = Column(String, ForeignKey("papers.id", ondelete="CASCADE"), nullable=False, index=True)
    type = Column(Enum(AnnotationType), nullable=False, default=AnnotationType.HIGHLIGHT)
    selected_text = Column(Text, nullable=True)
    note_content = Column(Text, nullable=True)
    page_number = Column(Integer, nullable=True)
    position = Column(Text, nullable=True)  # JSON string with position data
    color = Column(String(7), nullable=True, default="#FFFF00")  # Hex color
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<Annotation(id={self.id}, type={self.type}, paper_id={self.paper_id})>"

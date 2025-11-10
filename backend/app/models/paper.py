"""
Paper model for storing uploaded scientific papers.
"""
from sqlalchemy import Column, String, Text, DateTime, Integer, JSON
from sqlalchemy.sql import func
from datetime import datetime
from .database import Base


class Paper(Base):
    """
    Represents an uploaded scientific paper.

    Attributes:
        id: Unique identifier
        filename: Original filename of the uploaded PDF
        title: Extracted or user-provided title
        authors: List of authors (if extracted)
        abstract: Paper abstract (if extracted)
        content: Full text content extracted from PDF
        metadata: Additional metadata (page count, etc.)
        file_path: Path to the stored PDF file
        created_at: Timestamp of upload
        updated_at: Timestamp of last update
    """

    __tablename__ = "papers"

    id = Column(String, primary_key=True, index=True)
    filename = Column(String, nullable=False)
    title = Column(String, nullable=True)
    authors = Column(Text, nullable=True)  # JSON string of authors list
    abstract = Column(Text, nullable=True)
    content = Column(Text, nullable=False)  # Full extracted text
    metadata = Column(JSON, nullable=True)  # Additional metadata
    file_path = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<Paper(id={self.id}, title={self.title})>"

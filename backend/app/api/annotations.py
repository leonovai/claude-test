"""
API endpoints for annotation management (create, retrieve, update, delete).
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
import uuid

from app.models import Annotation, Paper, get_db
from app.models.schemas import (
    AnnotationCreate,
    AnnotationUpdate,
    AnnotationResponse
)

router = APIRouter(prefix="/annotations", tags=["annotations"])


@router.post("", response_model=AnnotationResponse, status_code=status.HTTP_201_CREATED)
async def create_annotation(
    annotation: AnnotationCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new annotation (highlight, note, or bookmark).

    - **paper_id**: ID of the paper
    - **type**: Type of annotation (highlight, note, bookmark)
    - **selected_text**: The text that was selected
    - **note_content**: User's note/comment
    - **page_number**: Page where annotation appears
    - **position**: Position data (JSON string)
    - **color**: Highlight color (hex code)
    """
    # Verify paper exists
    result = await db.execute(
        select(Paper).where(Paper.id == annotation.paper_id)
    )
    paper = result.scalar_one_or_none()

    if not paper:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Paper not found"
        )

    # Create annotation
    annotation_id = str(uuid.uuid4())
    db_annotation = Annotation(
        id=annotation_id,
        paper_id=annotation.paper_id,
        type=annotation.type,
        selected_text=annotation.selected_text,
        note_content=annotation.note_content,
        page_number=annotation.page_number,
        position=annotation.position,
        color=annotation.color,
    )

    db.add(db_annotation)
    await db.commit()
    await db.refresh(db_annotation)

    return db_annotation


@router.get("/paper/{paper_id}", response_model=List[AnnotationResponse])
async def get_paper_annotations(
    paper_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get all annotations for a specific paper.

    - **paper_id**: ID of the paper
    """
    result = await db.execute(
        select(Annotation)
        .where(Annotation.paper_id == paper_id)
        .order_by(Annotation.created_at.desc())
    )
    annotations = result.scalars().all()
    return annotations


@router.get("/{annotation_id}", response_model=AnnotationResponse)
async def get_annotation(
    annotation_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get a specific annotation by ID.

    - **annotation_id**: ID of the annotation
    """
    result = await db.execute(
        select(Annotation).where(Annotation.id == annotation_id)
    )
    annotation = result.scalar_one_or_none()

    if not annotation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Annotation not found"
        )

    return annotation


@router.patch("/{annotation_id}", response_model=AnnotationResponse)
async def update_annotation(
    annotation_id: str,
    annotation_update: AnnotationUpdate,
    db: AsyncSession = Depends(get_db)
):
    """
    Update an existing annotation.

    - **annotation_id**: ID of the annotation
    - **note_content**: Updated note content
    - **color**: Updated highlight color
    """
    result = await db.execute(
        select(Annotation).where(Annotation.id == annotation_id)
    )
    annotation = result.scalar_one_or_none()

    if not annotation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Annotation not found"
        )

    # Update fields
    if annotation_update.note_content is not None:
        annotation.note_content = annotation_update.note_content
    if annotation_update.color is not None:
        annotation.color = annotation_update.color

    await db.commit()
    await db.refresh(annotation)

    return annotation


@router.delete("/{annotation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_annotation(
    annotation_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Delete an annotation.

    - **annotation_id**: ID of the annotation
    """
    result = await db.execute(
        select(Annotation).where(Annotation.id == annotation_id)
    )
    annotation = result.scalar_one_or_none()

    if not annotation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Annotation not found"
        )

    await db.delete(annotation)
    await db.commit()

    return None

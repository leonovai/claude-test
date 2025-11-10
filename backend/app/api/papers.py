"""
API endpoints for paper management (upload, retrieve, delete).
"""
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
import uuid

from app.models import Paper, get_db
from app.models.schemas import PaperResponse, PaperSummary, UploadResponse
from app.services import pdf_service
from app.core.config import settings

router = APIRouter(prefix="/papers", tags=["papers"])


@router.post("/upload", response_model=UploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_paper(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db)
):
    """
    Upload and parse a PDF paper.

    - **file**: PDF file to upload

    Returns the parsed paper with extracted content and metadata.
    """
    # Validate file type
    if not file.filename.endswith('.pdf'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF files are allowed"
        )

    # Check file size
    content = await file.read()
    if len(content) > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File size exceeds maximum allowed size of {settings.MAX_UPLOAD_SIZE} bytes"
        )

    try:
        # Save uploaded file
        file_path = await pdf_service.save_uploaded_file(content, file.filename)

        # Parse PDF
        parsed_data = await pdf_service.parse_pdf(file_path)

        # Create paper record in database
        paper_id = str(uuid.uuid4())
        paper = Paper(
            id=paper_id,
            filename=file.filename,
            title=parsed_data["title"],
            authors=parsed_data["authors"],
            abstract=parsed_data["abstract"],
            content=parsed_data["content"],
            metadata=parsed_data["metadata"],
            file_path=file_path,
        )

        db.add(paper)
        await db.commit()
        await db.refresh(paper)

        return {
            "paper": paper,
            "message": "Paper uploaded and processed successfully"
        }

    except Exception as e:
        # Clean up file if database operation fails
        if 'file_path' in locals():
            await pdf_service.delete_paper(file_path)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing paper: {str(e)}"
        )


@router.get("", response_model=List[PaperSummary])
async def list_papers(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """
    Get a list of all uploaded papers.

    - **skip**: Number of records to skip (pagination)
    - **limit**: Maximum number of records to return
    """
    result = await db.execute(
        select(Paper)
        .order_by(Paper.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    papers = result.scalars().all()
    return papers


@router.get("/{paper_id}", response_model=PaperResponse)
async def get_paper(
    paper_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get a specific paper by ID.

    - **paper_id**: The unique identifier of the paper
    """
    result = await db.execute(
        select(Paper).where(Paper.id == paper_id)
    )
    paper = result.scalar_one_or_none()

    if not paper:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Paper not found"
        )

    return paper


@router.delete("/{paper_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_paper(
    paper_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Delete a paper and its associated file.

    - **paper_id**: The unique identifier of the paper
    """
    result = await db.execute(
        select(Paper).where(Paper.id == paper_id)
    )
    paper = result.scalar_one_or_none()

    if not paper:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Paper not found"
        )

    # Delete the physical file
    await pdf_service.delete_paper(paper.file_path)

    # Delete from database
    await db.delete(paper)
    await db.commit()

    return None

"""
API endpoints for chat sessions and messaging.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
import uuid
import json

from app.models import ChatSession, ChatMessage, Paper, Annotation, get_db
from app.models.schemas import (
    ChatSessionCreate,
    ChatSessionUpdate,
    ChatSessionResponse,
    ChatMessageResponse,
    ChatRequest,
    ChatResponse,
)
from app.services import llm_service

router = APIRouter(prefix="/chat", tags=["chat"])


# ===== Chat Sessions =====

@router.post("/sessions", response_model=ChatSessionResponse, status_code=status.HTTP_201_CREATED)
async def create_chat_session(
    session: ChatSessionCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new chat session for a paper.

    - **paper_id**: ID of the paper to chat about
    - **title**: Optional title for the session
    """
    # Verify paper exists
    result = await db.execute(
        select(Paper).where(Paper.id == session.paper_id)
    )
    paper = result.scalar_one_or_none()

    if not paper:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Paper not found"
        )

    # Create session
    session_id = str(uuid.uuid4())
    db_session = ChatSession(
        id=session_id,
        paper_id=session.paper_id,
        title=session.title,
        is_active=True,
    )

    db.add(db_session)
    await db.commit()
    await db.refresh(db_session)

    return db_session


@router.get("/sessions/paper/{paper_id}", response_model=List[ChatSessionResponse])
async def get_paper_sessions(
    paper_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get all chat sessions for a specific paper.

    - **paper_id**: ID of the paper
    """
    result = await db.execute(
        select(ChatSession)
        .where(ChatSession.paper_id == paper_id)
        .order_by(ChatSession.updated_at.desc())
    )
    sessions = result.scalars().all()
    return sessions


@router.get("/sessions/{session_id}", response_model=ChatSessionResponse)
async def get_chat_session(
    session_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get a specific chat session.

    - **session_id**: ID of the session
    """
    result = await db.execute(
        select(ChatSession).where(ChatSession.id == session_id)
    )
    session = result.scalar_one_or_none()

    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found"
        )

    return session


@router.patch("/sessions/{session_id}", response_model=ChatSessionResponse)
async def update_chat_session(
    session_id: str,
    session_update: ChatSessionUpdate,
    db: AsyncSession = Depends(get_db)
):
    """
    Update a chat session.

    - **session_id**: ID of the session
    - **title**: New title
    - **is_active**: Active status
    """
    result = await db.execute(
        select(ChatSession).where(ChatSession.id == session_id)
    )
    session = result.scalar_one_or_none()

    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found"
        )

    # Update fields
    if session_update.title is not None:
        session.title = session_update.title
    if session_update.is_active is not None:
        session.is_active = session_update.is_active

    await db.commit()
    await db.refresh(session)

    return session


@router.delete("/sessions/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_chat_session(
    session_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Delete a chat session and all its messages.

    - **session_id**: ID of the session
    """
    result = await db.execute(
        select(ChatSession).where(ChatSession.id == session_id)
    )
    session = result.scalar_one_or_none()

    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found"
        )

    await db.delete(session)
    await db.commit()

    return None


# ===== Chat Messages =====

@router.get("/sessions/{session_id}/messages", response_model=List[ChatMessageResponse])
async def get_session_messages(
    session_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get all messages in a chat session.

    - **session_id**: ID of the session
    """
    # Verify session exists
    result = await db.execute(
        select(ChatSession).where(ChatSession.id == session_id)
    )
    session = result.scalar_one_or_none()

    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found"
        )

    # Get messages
    result = await db.execute(
        select(ChatMessage)
        .where(ChatMessage.session_id == session_id)
        .order_by(ChatMessage.created_at.asc())
    )
    messages = result.scalars().all()
    return messages


@router.post("/messages", response_model=ChatResponse)
async def send_message(
    chat_request: ChatRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Send a message in a chat session and get AI response.

    - **session_id**: ID of the chat session
    - **message**: User's message
    - **include_annotations**: Whether to include paper annotations in context
    """
    # Verify session exists and get paper
    result = await db.execute(
        select(ChatSession).where(ChatSession.id == chat_request.session_id)
    )
    session = result.scalar_one_or_none()

    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found"
        )

    # Get paper
    result = await db.execute(
        select(Paper).where(Paper.id == session.paper_id)
    )
    paper = result.scalar_one_or_none()

    if not paper:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Associated paper not found"
        )

    # Get annotations if requested
    annotations = []
    if chat_request.include_annotations:
        result = await db.execute(
            select(Annotation).where(Annotation.paper_id == paper.id)
        )
        db_annotations = result.scalars().all()
        annotations = [
            {
                "type": ann.type.value,
                "selected_text": ann.selected_text,
                "note_content": ann.note_content,
                "page_number": ann.page_number,
            }
            for ann in db_annotations
        ]

    # Get chat history
    result = await db.execute(
        select(ChatMessage)
        .where(ChatMessage.session_id == session.id)
        .order_by(ChatMessage.created_at.asc())
    )
    history_messages = result.scalars().all()
    chat_history = [
        {"role": msg.role.value, "content": msg.content}
        for msg in history_messages
    ]

    # Save user message
    user_message_id = str(uuid.uuid4())
    user_message = ChatMessage(
        id=user_message_id,
        session_id=session.id,
        role="user",
        content=chat_request.message,
    )
    db.add(user_message)

    # Generate AI response
    try:
        ai_response_text = await llm_service.generate_response(
            user_message=chat_request.message,
            paper_content=paper.content,
            annotations=annotations if annotations else None,
            chat_history=chat_history,
        )

        # Save AI response
        ai_message_id = str(uuid.uuid4())
        ai_message = ChatMessage(
            id=ai_message_id,
            session_id=session.id,
            role="assistant",
            content=ai_response_text,
            context_used=json.dumps({"annotations_count": len(annotations)}) if annotations else None,
        )
        db.add(ai_message)

        # If this is the first message, generate a title for the session
        if len(chat_history) == 0:
            title = await llm_service.generate_title(chat_request.message)
            session.title = title

        await db.commit()
        await db.refresh(user_message)
        await db.refresh(ai_message)

        return {
            "message": user_message,
            "response": ai_message,
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating response: {str(e)}"
        )

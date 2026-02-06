from fastapi import APIRouter, Depends, HTTPException, status, Request
from pydantic import BaseModel
from typing import List
from sqlmodel import Session
from backend.app.middleware.auth import get_current_user_from_header, verify_user_id_from_token_vs_request_path
from backend.services.conversation_service import (
    get_conversations_by_user,
    get_conversation_by_id
)
from backend.services.message_service import get_messages_by_conversation
from backend.db import get_session
from backend.app.schemas.conversation import Conversation
from backend.app.schemas.message import Message

router = APIRouter(prefix="/api", tags=["conversation"])

class ConversationSummary(BaseModel):
    id: str
    title: str
    created_at: str
    updated_at: str

class MessageDetail(BaseModel):
    id: str
    role: str
    content: str
    created_at: str

@router.get("/{user_id}/conversations")
async def get_user_conversations(
    user_id: str,
    request: Request,
    db_session: Session = Depends(get_session)
):
    """
    GET /api/{user_id}/conversations endpoint
    Purpose: List user conversations
    """
    # Get the authorization header
    authorization = request.headers.get("Authorization")

    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authorization header is required",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Verify JWT token and get user_id from token
    token_user_id = await get_current_user_from_header(authorization)

    # Verify that user_id from token matches user_id in URL path
    if not verify_user_id_from_token_vs_request_path(token_user_id, user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: user_id mismatch"
        )

    # Get conversations for the user
    conversations = get_conversations_by_user(db_session, user_id)

    # Format the response
    result = []
    for conv in conversations:
        result.append(ConversationSummary(
            id=conv.id,
            title=conv.title or f"Conversation {conv.id[:8]}...",
            created_at=conv.created_at.isoformat() if conv.created_at else "",
            updated_at=conv.updated_at.isoformat() if conv.updated_at else ""
        ))

    return result

@router.get("/{user_id}/conversations/{conversation_id}")
async def get_conversation_detail(
    user_id: str,
    conversation_id: str,
    request: Request,
    db_session: Session = Depends(get_session)
):
    """
    GET /api/{user_id}/conversations/{id} endpoint
    Purpose: Get conversation history
    """
    # Get the authorization header
    authorization = request.headers.get("Authorization")

    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authorization header is required",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Verify JWT token and get user_id from token
    token_user_id = await get_current_user_from_header(authorization)

    # Verify that user_id from token matches user_id in URL path
    if not verify_user_id_from_token_vs_request_path(token_user_id, user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: user_id mismatch"
        )

    # Get the specific conversation
    conversation = get_conversation_by_id(db_session, conversation_id)
    if not conversation or conversation.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found or access denied"
        )

    # Get messages for this conversation
    messages = get_messages_by_conversation(db_session, conversation_id)

    # Format the response
    result = []
    for msg in messages:
        result.append(MessageDetail(
            id=msg.id,
            role=msg.role.value,
            content=msg.content,
            created_at=msg.created_at.isoformat() if msg.created_at else ""
        ))

    return result
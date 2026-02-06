from fastapi import APIRouter, Depends, HTTPException, status, Request
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from sqlmodel import Session
import logging
import asyncio
from concurrent.futures import ThreadPoolExecutor

import sys
import os

# Set up logging
logger = logging.getLogger(__name__)

# Add backend root to path to enable imports
backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from auth import get_current_user, verify_user_id_match
from services.conversation_service import create_conversation, get_conversation_by_id, get_conversations_by_user
from services.message_service import create_message, get_messages_by_conversation
from schemas.conversation import MessageCreate
from db import get_session
from schemas.conversation import RoleType, ConversationCreate

# Import the chat agent dynamically to avoid import issues
import importlib.util
agent_spec = importlib.util.spec_from_file_location("chat_agent", os.path.join(backend_dir, "agents", "chat_agent.py"))
chat_agent_module = importlib.util.module_from_spec(agent_spec)
agent_spec.loader.exec_module(chat_agent_module)
chat_agent = chat_agent_module.chat_agent

router = APIRouter(prefix="/api", tags=["chat"])

class ChatRequest(BaseModel):
    conversation_id: Optional[str] = None
    message: str

class ChatResponse(BaseModel):
    conversation_id: str
    response: str
    tool_calls: List[str]

# Thread pool executor for running sync operations
executor = ThreadPoolExecutor(max_workers=4)

@router.post("/{user_id}/chat")
async def chat_endpoint(
    request: Request,
    user_id: str,
    chat_request: ChatRequest,
    db_session: Session = Depends(get_session)
):
    """
    POST /api/{user_id}/chat endpoint
    Purpose: Handle incoming chat message, run AI agent, call MCP tools, and return AI response.
    """
    # Verify JWT token and get user_id from token
    token_user_id = await get_current_user(request)

    # Verify that user_id from token matches user_id in URL path
    if not verify_user_id_match(token_user_id, user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: user_id mismatch"
        )

    # Load conversation history if conversation_id is provided
    conversation_history = []
    current_conversation_id = chat_request.conversation_id

    if current_conversation_id:
        # Retrieve existing conversation
        conversation = get_conversation_by_id(db_session, current_conversation_id)
        if not conversation or conversation.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Conversation not found or access denied"
            )

        # Load messages for this conversation
        messages = get_messages_by_conversation(db_session, current_conversation_id)
        for msg in messages:
            conversation_history.append({
                "role": msg.role.value,
                "content": msg.content
            })
    else:
        # Create a new conversation
        new_conversation_data = ConversationCreate(user_id=user_id, title=f"Chat: {chat_request.message[:50]}...")
        new_conversation = create_conversation(db_session, new_conversation_data)
        current_conversation_id = new_conversation.id

    # Create user message in the database
    user_message = MessageCreate(
        conversation_id=current_conversation_id,
        role=RoleType.user,
        content=chat_request.message
    )
    created_message = create_message(db_session, user_message)

    # Commit the user message to ensure it's persisted before AI processing
    db_session.commit()

        # Process the message with the AI agent in a thread pool to avoid blocking
    loop = asyncio.get_event_loop()
    result = await loop.run_in_executor(
        executor,
        chat_agent.process_message,
        chat_request.message,
        user_id,
        conversation_history
    )

    # Create AI response message in the database
    ai_message = MessageCreate(
        conversation_id=current_conversation_id,
        role=RoleType.assistant,
        content=result.get("response", "I processed your request.")
    )
    created_ai_message = create_message(db_session, ai_message)

    # Ensure all database changes are committed before returning response
    db_session.commit()

    # Refresh the session to ensure all changes are visible
    db_session.refresh(created_ai_message)

    # Check if any task-related tools were called to trigger frontend refresh
    tool_calls_performed = result.get("tool_calls", [])
    has_task_operations = any(tool_name in ['add_task', 'complete_task', 'delete_task', 'update_task', 'list_tasks']
                             for tool_name in tool_calls_performed)

    # Log the tool calls for debugging
    logger.info(f"Tool calls performed for user {user_id}: {tool_calls_performed}")

    # Return the response
    response = ChatResponse(
        conversation_id=current_conversation_id,
        response=result.get("response", "I processed your request."),
        tool_calls=tool_calls_performed
    )

    # If task operations were performed, add a special header to indicate this
    # (Note: In FastAPI, we can't add headers after response is returned, so we'll rely on the response structure)
    return response
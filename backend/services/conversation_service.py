from sqlmodel import Session, select
from typing import List, Optional
from datetime import datetime
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models import Conversation, Message
from schemas.conversation import ConversationCreate, ConversationUpdate, MessageCreate, MessageUpdate

def create_conversation(db_session: Session, conversation_data: ConversationCreate) -> Conversation:
    """
    Create a new conversation
    """
    conversation = Conversation(
        user_id=conversation_data.user_id,
        title=conversation_data.title,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )

    db_session.add(conversation)
    db_session.commit()
    db_session.refresh(conversation)

    return conversation

def get_conversation_by_id(db_session: Session, conversation_id: str) -> Optional[Conversation]:
    """
    Get a conversation by its ID
    """
    statement = select(Conversation).where(Conversation.id == conversation_id)
    return db_session.exec(statement).first()

def get_conversations_by_user(db_session: Session, user_id: str) -> List[Conversation]:
    """
    Get all conversations for a specific user
    """
    statement = select(Conversation).where(Conversation.user_id == user_id)
    return db_session.exec(statement).all()

def update_conversation(db_session: Session, conversation_id: str, update_data: ConversationUpdate) -> Optional[Conversation]:
    """
    Update a conversation
    """
    conversation = get_conversation_by_id(db_session, conversation_id)
    if conversation:
        for key, value in update_data.dict(exclude_unset=True).items():
            setattr(conversation, key, value)
        conversation.updated_at = datetime.utcnow()

        db_session.add(conversation)
        db_session.commit()
        db_session.refresh(conversation)

    return conversation

def delete_conversation(db_session: Session, conversation_id: str) -> bool:
    """
    Delete a conversation
    """
    conversation = get_conversation_by_id(db_session, conversation_id)
    if conversation:
        db_session.delete(conversation)
        db_session.commit()
        return True

    return False

def create_message(db_session: Session, message_data: MessageCreate) -> Message:
    """
    Create a new message in a conversation
    """
    message = Message(
        conversation_id=message_data.conversation_id,
        role=message_data.role,
        content=message_data.content,
        created_at=datetime.utcnow()
    )

    db_session.add(message)
    db_session.commit()
    db_session.refresh(message)

    # Update conversation's updated_at timestamp
    conversation = get_conversation_by_id(db_session, message_data.conversation_id)
    if conversation:
        conversation.updated_at = datetime.utcnow()
        db_session.add(conversation)
        db_session.commit()

    return message

def get_messages_by_conversation(db_session: Session, conversation_id: str) -> List[Message]:
    """
    Get all messages for a specific conversation
    """
    statement = select(Message).where(Message.conversation_id == conversation_id).order_by(Message.created_at)
    return db_session.exec(statement).all()

def get_message_by_id(db_session: Session, message_id: str) -> Optional[Message]:
    """
    Get a message by its ID
    """
    statement = select(Message).where(Message.id == message_id)
    return db_session.exec(statement).first()

def update_message(db_session: Session, message_id: str, update_data: MessageUpdate) -> Optional[Message]:
    """
    Update a message
    """
    message = get_message_by_id(db_session, message_id)
    if message:
        for key, value in update_data.dict(exclude_unset=True).items():
            setattr(message, key, value)

        db_session.add(message)
        db_session.commit()
        db_session.refresh(message)

    return message

def delete_message(db_session: Session, message_id: str) -> bool:
    """
    Delete a message
    """
    message = get_message_by_id(db_session, message_id)
    if message:
        db_session.delete(message)
        db_session.commit()
        return True

    return False
from sqlmodel import Session, select
from typing import List, Optional
from datetime import datetime
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models import Message
from schemas.conversation import MessageCreate, MessageUpdate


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
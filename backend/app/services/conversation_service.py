from sqlmodel import Session, select
from typing import List, Optional
from datetime import datetime
from ..models.conversation import Conversation, Message
from ..schemas.conversation import ConversationCreate, ConversationUpdate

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
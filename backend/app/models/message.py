from sqlmodel import SQLModel, Field, Relationship
from typing import Optional
from datetime import datetime
from enum import Enum

class RoleType(str, Enum):
    user = "user"
    assistant = "assistant"
    system = "system"

class Message(SQLModel, table=True):
    """
    Message model representing an individual message in a conversation
    """
    id: Optional[str] = Field(default=None, primary_key=True)  # Using UUID string as primary key
    conversation_id: str = Field(foreign_key="conversation.id", index=True)  # Foreign key to conversation
    role: RoleType = Field(sa_column_kwargs={"default": "user"})  # Role: user, assistant, or system
    content: str = Field(max_length=5000)  # Message content, limited to 5000 chars
    created_at: datetime = Field(default_factory=datetime.utcnow)  # Auto-generated on creation

    # Relationship to conversation
    conversation: Optional["Conversation"] = Relationship(back_populates="messages")
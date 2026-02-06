from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from datetime import datetime
from enum import Enum

class RoleType(str, Enum):
    user = "user"
    assistant = "assistant"
    system = "system"

class Conversation(SQLModel, table=True):
    """
    Conversation model representing a conversation thread between user and AI assistant
    """
    id: Optional[str] = Field(default=None, primary_key=True)  # Using UUID string as primary key
    user_id: str = Field(index=True)  # Index for efficient user-based queries
    title: Optional[str] = Field(default=None, max_length=200)  # Optional title, generated from first message
    created_at: datetime = Field(default_factory=datetime.utcnow)  # Auto-generated on creation
    updated_at: datetime = Field(default_factory=datetime.utcnow)  # Auto-generated on updates

    # Relationship to messages
    messages: List["Message"] = Relationship(back_populates="conversation")
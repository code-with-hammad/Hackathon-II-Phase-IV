from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from enum import Enum

class RoleType(str, Enum):
    user = "user"
    assistant = "assistant"
    system = "system"

class ConversationBase(BaseModel):
    user_id: str
    title: Optional[str] = None

class ConversationCreate(ConversationBase):
    pass

class ConversationUpdate(BaseModel):
    title: Optional[str] = None

class Conversation(ConversationBase):
    id: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class MessageBase(BaseModel):
    conversation_id: str
    role: RoleType
    content: str

class MessageCreate(MessageBase):
    pass

class MessageUpdate(BaseModel):
    content: Optional[str] = None

class Message(MessageBase):
    id: str
    created_at: datetime

    class Config:
        from_attributes = True
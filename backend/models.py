from sqlmodel import SQLModel, Field, create_engine, Relationship
from typing import Optional
from datetime import datetime, timezone
import os
from dotenv import load_dotenv
from enum import Enum
import bcrypt

# Load environment variables
load_dotenv()

# Get database URL from environment
DATABASE_URL = os.getenv("DATABASE_URL", "")
if not DATABASE_URL:
    print("WARNING: DATABASE_URL environment variable not set. Using default Neon PostgreSQL URL.")
    DATABASE_URL = "postgresql://neondb_owner:npg_gLmc08oIVnfb@ep-withered-rice-a76zh84t-pooler.ap-southeast-2.aws.neon.tech/neondb?sslmode=require&channel_binding=require"

# Create the database engine
engine = create_engine(DATABASE_URL, echo=True)

class RoleType(str, Enum):
    user = "user"
    assistant = "assistant"
    system = "system"

class User(SQLModel, table=True):
    """
    User model representing an authenticated user
    """
    id: Optional[int] = Field(default=None, primary_key=True)  # Integer ID to match existing DB
    email: str = Field(unique=True, index=True, max_length=255)
    name: Optional[str] = Field(default=None, max_length=255)
    hashed_password: str = Field(max_length=255)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    def verify_password(self, plain_password: str) -> bool:
        """
        Verify a plain password against the hashed password
        """
        return bcrypt.checkpw(plain_password.encode('utf-8'), self.hashed_password.encode('utf-8'))

    @staticmethod
    def hash_password(plain_password: str) -> str:
        """
        Hash a plain password
        """
        return bcrypt.hashpw(plain_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

class Task(SQLModel, table=True):
    """
    Task model representing a user's task
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(index=True)  # Index for efficient user-based queries - should match User.id type
    title: str = Field(min_length=1, max_length=200)  # Title between 1-200 chars
    description: Optional[str] = Field(default=None)  # Optional description
    completed: bool = Field(default=False)  # Default to not completed
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))  # Auto-generated on creation
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))  # Auto-generated on creation and updates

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
    messages: list["Message"] = Relationship(back_populates="conversation")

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

# Note: Using forward references for circular relationships between Conversation and Message

def create_db_and_tables():
    """
    Create database tables
    """
    SQLModel.metadata.create_all(engine)
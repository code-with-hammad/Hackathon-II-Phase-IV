from sqlmodel import create_engine, Session
from typing import Generator
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get database URL from environment
# Use SQLite for development, PostgreSQL for production
env = os.getenv("ENVIRONMENT", "development")  # Default to development
if env == "production":
    DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://neondb_owner:npg_gLmc08oIVnfb@ep-withered-rice-a76zh84t-pooler.ap-southeast-2.aws.neon.tech/neondb?sslmode=require&channel_binding=require")
else:
    # Use local SQLite database for development
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./todo_app.db")

# Create the database engine
engine = create_engine(DATABASE_URL, echo=True)

def get_session() -> Generator[Session, None, None]:
    """
    Get a database session for dependency injection
    """
    with Session(engine) as session:
        yield session
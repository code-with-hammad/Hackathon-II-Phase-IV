"""
MCP Tool: add_task
Purpose: Create a new task for the authenticated user
"""

from pydantic import BaseModel
from typing import Optional
from sqlmodel import Session, select
from backend.models import Task
from backend.db import engine
import uuid
from datetime import datetime

class AddTaskInput(BaseModel):
    user_id: str
    title: str
    description: Optional[str] = None

class AddTaskOutput(BaseModel):
    task_id: str
    status: str
    title: str
    description: Optional[str] = None

def add_task_tool(input_data: AddTaskInput) -> AddTaskOutput:
    """
    MCP Tool: add_task
    Purpose: Create a new task for the authenticated user
    Parameters: user_id (string, required), title (string, required), description (string, optional)
    Returns: task_id, status, title
    Acceptance Criteria: User can add a new task via natural language; task is persisted; user_id is enforced.
    """
    # Validate input
    if not input_data.user_id or not input_data.title:
        raise ValueError("user_id and title are required fields")

    # Convert user_id to integer (since the database expects integer)
    try:
        user_id_int = int(input_data.user_id)
    except ValueError:
        raise ValueError(f"user_id must be a valid integer, got: {input_data.user_id}")

    # Create a new task
    with Session(engine) as session:
        task = Task(
            user_id=user_id_int,
            title=input_data.title,
            description=input_data.description,
            completed=False,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )

        session.add(task)
        session.commit()
        session.refresh(task)

        # Return the created task information
        return AddTaskOutput(
            task_id=str(task.id) if task.id else "",
            status="success",
            title=task.title,
            description=task.description
        )
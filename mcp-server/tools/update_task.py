"""
MCP Tool: update_task
Purpose: Update task title/description
"""

from pydantic import BaseModel
from typing import Optional
from sqlmodel import Session, select
from backend.models import Task
from backend.db import engine
from datetime import datetime

class UpdateTaskInput(BaseModel):
    user_id: str
    task_id: str
    title: Optional[str] = None
    description: Optional[str] = None

class UpdateTaskOutput(BaseModel):
    task_id: str
    status: str
    title: str

def update_task_tool(input_data: UpdateTaskInput) -> UpdateTaskOutput:
    """
    MCP Tool: update_task
    Purpose: Update task title/description
    Parameters: user_id, task_id, title (optional), description (optional)
    Returns: task_id, status, title
    Acceptance Criteria: Task updated; user_id enforced; partial updates supported.
    """
    # Validate input
    if not input_data.user_id or not input_data.task_id:
        raise ValueError("user_id and task_id are required")

    # Convert user_id and task_id to integers (since the database expects integers)
    try:
        user_id_int = int(input_data.user_id)
        task_id_int = int(input_data.task_id)
    except ValueError:
        raise ValueError(f"user_id and task_id must be valid integers, got: user_id={input_data.user_id}, task_id={input_data.task_id}")

    with Session(engine) as session:
        # First, find the task to ensure it belongs to the user
        statement = select(Task).where(
            Task.id == task_id_int,
            Task.user_id == user_id_int
        )
        task = session.exec(statement).first()

        if not task:
            raise ValueError(f"Task with id {input_data.task_id} not found for user {input_data.user_id}")

        # Update the task with provided fields
        if input_data.title is not None:
            task.title = input_data.title
        if input_data.description is not None:
            task.description = input_data.description

        task.updated_at = datetime.utcnow()

        session.add(task)
        session.commit()
        session.refresh(task)

        return UpdateTaskOutput(
            task_id=str(task.id) if task.id else "",
            status="updated",
            title=task.title
        )
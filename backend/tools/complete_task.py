"""
MCP Tool: complete_task
Purpose: Mark a task as complete
"""

from pydantic import BaseModel
from typing import Optional
from sqlmodel import Session, select
from ..models import Task
from ..db import engine
from datetime import datetime

class CompleteTaskInput(BaseModel):
    user_id: str
    task_id: str

class CompleteTaskOutput(BaseModel):
    task_id: str
    status: str
    title: str

def complete_task(input_data: CompleteTaskInput) -> CompleteTaskOutput:
    """
    MCP Tool: complete_task
    Purpose: Mark a task as complete
    Parameters: user_id, task_id
    Returns: task_id, status, title
    Acceptance Criteria: Task status updated; only for authenticated user's task.
    """
    # Validate input
    if not input_data.user_id or not input_data.task_id:
        raise ValueError("user_id and task_id are required")

    # Convert user_id string to int for database compatibility
    try:
        user_id_int = int(input_data.user_id)
    except ValueError:
        raise ValueError(f"Invalid user_id: {input_data.user_id}")

    # Convert task_id string to int for database compatibility
    try:
        task_id_int = int(input_data.task_id)
    except ValueError:
        raise ValueError(f"Invalid task_id: {input_data.task_id}")

    with Session(engine) as session:
        # First, find the task to ensure it belongs to the user
        statement = select(Task).where(
            Task.id == task_id_int,
            Task.user_id == user_id_int
        )
        task = session.exec(statement).first()

        if not task:
            raise ValueError(f"Task with id {input_data.task_id} not found for user {input_data.user_id}")

        # Update the task completion status
        task.completed = True
        task.updated_at = datetime.utcnow()

        session.add(task)
        session.commit()
        session.refresh(task)

        return CompleteTaskOutput(
            task_id=str(task.id) if task.id else "",
            status="completed" if task.completed else "pending",
            title=task.title
        )
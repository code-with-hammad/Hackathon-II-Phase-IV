"""
MCP Tool: delete_task
Purpose: Delete a task
"""

from pydantic import BaseModel
from typing import Optional
from sqlmodel import Session, select
from ..models import Task
from ..db import engine

class DeleteTaskInput(BaseModel):
    user_id: str
    task_id: str

class DeleteTaskOutput(BaseModel):
    task_id: str
    status: str
    title: str

def delete_task(input_data: DeleteTaskInput) -> DeleteTaskOutput:
    """
    MCP Tool: delete_task
    Purpose: Delete a task
    Parameters: user_id, task_id
    Returns: task_id, status, title
    Acceptance Criteria: Task removed from database; user_id enforced.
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

        # Store task details before deletion for response
        task_title = task.title
        task_id = str(task.id) if task.id else ""

        # Delete the task
        session.delete(task)
        session.commit()

        return DeleteTaskOutput(
            task_id=task_id,
            status="deleted",
            title=task_title
        )
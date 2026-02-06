"""
MCP Tool: list_tasks
Purpose: List tasks for the authenticated user
"""

from pydantic import BaseModel
from typing import List, Optional
from sqlmodel import Session, select
from backend.models import Task
from backend.db import engine
from enum import Enum

class TaskStatusFilter(str, Enum):
    all = "all"
    pending = "pending"
    completed = "completed"

class ListTasksInput(BaseModel):
    user_id: str
    status: Optional[TaskStatusFilter] = "all"

class TaskItem(BaseModel):
    id: str
    title: str
    completed: bool
    created_at: str
    updated_at: str

class ListTasksOutput(BaseModel):
    tasks: List[TaskItem]

def list_tasks_tool(input_data: ListTasksInput) -> ListTasksOutput:
    """
    MCP Tool: list_tasks
    Purpose: List tasks for the authenticated user
    Parameters: user_id (string, required), status (optional: all/pending/completed)
    Returns: Array of task objects (id, title, completed)
    Acceptance Criteria: Only user's tasks returned; filter works as expected.
    """
    # Validate input
    if not input_data.user_id:
        raise ValueError("user_id is required")

    # Convert user_id to integer (since the database expects integer)
    try:
        user_id_int = int(input_data.user_id)
    except ValueError:
        raise ValueError(f"user_id must be a valid integer, got: {input_data.user_id}")

    with Session(engine) as session:
        # Build query based on status filter
        query = select(Task).where(Task.user_id == user_id_int)

        if input_data.status == "pending":
            query = query.where(Task.completed == False)
        elif input_data.status == "completed":
            query = query.where(Task.completed == True)

        tasks = session.exec(query).all()

        # Convert to output format
        task_items = []
        for task in tasks:
            task_items.append(
                TaskItem(
                    id=str(task.id) if task.id else "",
                    title=task.title,
                    completed=task.completed,
                    created_at=task.created_at.isoformat() if task.created_at else "",
                    updated_at=task.updated_at.isoformat() if task.updated_at else ""
                )
            )

        return ListTasksOutput(tasks=task_items)
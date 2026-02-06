from typing import List, Optional
from sqlmodel import Session, select
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models import Task
from schemas.task import TaskCreate, TaskUpdate

def get_tasks_by_user_id(session: Session, user_id: int, skip: int = 0, limit: int = 100) -> List[Task]:
    """
    Get all tasks for a specific user
    """
    statement = select(Task).where(Task.user_id == user_id).offset(skip).limit(limit)
    tasks = session.exec(statement).all()
    return tasks

def get_task_by_id_and_user_id(session: Session, task_id: int, user_id: int) -> Optional[Task]:
    """
    Get a specific task by its ID and user ID
    """
    statement = select(Task).where(Task.id == task_id, Task.user_id == user_id)
    task = session.exec(statement).first()
    return task

def create_task_for_user(session: Session, user_id: int, task_data: TaskCreate) -> Task:
    """
    Create a new task for a specific user
    """
    task = Task(
        user_id=user_id,
        title=task_data.title,
        description=task_data.description,
        completed=task_data.completed
    )
    session.add(task)
    session.commit()
    session.refresh(task)
    return task

def update_task_by_id(session: Session, task_id: int, user_id: int, task_data: TaskUpdate) -> Optional[Task]:
    """
    Update a specific task by its ID for a specific user
    """
    task = get_task_by_id_and_user_id(session, task_id, user_id)
    if task:
        update_data = task_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(task, field, value)
        from datetime import datetime, timezone
        task.updated_at = datetime.now(timezone.utc)  # Update the timestamp
        session.add(task)
        session.commit()
        session.refresh(task)
    return task

def delete_task_by_id(session: Session, task_id: int, user_id: int) -> bool:
    """
    Delete a specific task by its ID for a specific user
    """
    task = get_task_by_id_and_user_id(session, task_id, user_id)
    if task:
        session.delete(task)
        session.commit()
        return True
    return False

def update_task_completion_status(session: Session, task_id: int, user_id: int, completed: bool) -> Optional[Task]:
    """
    Update the completion status of a specific task
    """
    task = get_task_by_id_and_user_id(session, task_id, user_id)
    if task:
        task.completed = completed
        from datetime import datetime, timezone
        task.updated_at = datetime.now(timezone.utc)  # Update the timestamp
        session.add(task)
        session.commit()
        session.refresh(task)
    return task
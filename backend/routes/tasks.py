from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session
from typing import List
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from db import get_session
from auth import get_current_user, verify_user_id_match
from schemas.task import Task, TaskCreate, TaskUpdate
from services.task_service import (
    get_tasks_by_user_id,
    get_task_by_id_and_user_id,
    create_task_for_user,
    update_task_by_id,
    delete_task_by_id,
    update_task_completion_status
)

# Create the router
router = APIRouter()

@router.get("/{user_id}/tasks", response_model=List[Task])
def get_tasks(
    user_id: str,
    current_user_id: str = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Get all tasks for a specific user
    """
    # Verify that the authenticated user's ID matches the requested user ID
    if not verify_user_id_match(current_user_id, user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access forbidden: user ID mismatch"
        )

    # Convert user_id string to int for database query
    user_id_int = int(user_id)
    tasks = get_tasks_by_user_id(session, user_id_int)
    return tasks


@router.post("/{user_id}/tasks", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(
    user_id: str,
    task_data: TaskCreate,
    current_user_id: str = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Create a new task for a specific user
    """
    # Verify that the authenticated user's ID matches the requested user ID
    if not verify_user_id_match(current_user_id, user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access forbidden: user ID mismatch"
        )

    # Validate title length
    if not (1 <= len(task_data.title) <= 200):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Title must be between 1 and 200 characters"
        )

    # Convert user_id string to int for database query
    user_id_int = int(user_id)
    task = create_task_for_user(session, user_id_int, task_data)
    return task


@router.get("/{user_id}/tasks/{id}", response_model=Task)
def get_task(
    user_id: str,
    id: int,
    current_user_id: str = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Get a specific task for a user
    """
    # Verify that the authenticated user's ID matches the requested user ID
    if not verify_user_id_match(current_user_id, user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access forbidden: user ID mismatch"
        )

    # Convert user_id string to int for database query
    user_id_int = int(user_id)
    task = get_task_by_id_and_user_id(session, id, user_id_int)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    return task


@router.put("/{user_id}/tasks/{id}", response_model=Task)
def update_task(
    user_id: str,
    id: int,
    task_data: TaskUpdate,
    current_user_id: str = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Update a specific task for a user
    """
    # Verify that the authenticated user's ID matches the requested user ID
    if not verify_user_id_match(current_user_id, user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access forbidden: user ID mismatch"
        )

    # Validate title length if it's being updated
    if task_data.title is not None and not (1 <= len(task_data.title) <= 200):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Title must be between 1 and 200 characters"
        )

    # Convert user_id string to int for database query
    user_id_int = int(user_id)
    task = update_task_by_id(session, id, user_id_int, task_data)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    return task


@router.delete("/{user_id}/tasks/{id}")
def delete_task(
    user_id: str,
    id: int,
    current_user_id: str = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Delete a specific task for a user
    """
    # Verify that the authenticated user's ID matches the requested user ID
    if not verify_user_id_match(current_user_id, user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access forbidden: user ID mismatch"
        )

    # Convert user_id string to int for database query
    user_id_int = int(user_id)
    success = delete_task_by_id(session, id, user_id_int)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    return {"message": "Task deleted successfully"}


from pydantic import BaseModel

class TaskCompletionUpdate(BaseModel):
    completed: bool

@router.patch("/{user_id}/tasks/{id}/complete", response_model=Task)
def update_task_completion(
    user_id: str,
    id: int,
    task_update: TaskCompletionUpdate,
    current_user_id: str = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Update the completion status of a specific task
    """
    # Verify that the authenticated user's ID matches the requested user ID
    if not verify_user_id_match(current_user_id, user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access forbidden: user ID mismatch"
        )

    # Convert user_id string to int for database query
    user_id_int = int(user_id)
    task = update_task_completion_status(session, id, user_id_int, task_update.completed)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    return task
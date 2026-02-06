from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class TaskBase(BaseModel):
    """
    Base schema for task with common fields
    """
    title: str
    description: Optional[str] = None
    completed: bool = False

class TaskCreate(TaskBase):
    """
    Schema for creating a new task
    """
    title: str
    description: Optional[str] = None
    completed: bool = False

    class Config:
        json_schema_extra = {
            "example": {
                "title": "Sample Task",
                "description": "Task description",
                "completed": False
            }
        }

class TaskUpdate(BaseModel):
    """
    Schema for updating an existing task
    """
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None

    class Config:
        json_schema_extra = {
            "example": {
                "title": "Updated Task Title",
                "description": "Updated description",
                "completed": True
            }
        }

class Task(TaskBase):
    """
    Schema for returning task data with all fields including id and timestamps
    """
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
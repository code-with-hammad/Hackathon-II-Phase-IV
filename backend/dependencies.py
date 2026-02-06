from fastapi import Depends, HTTPException, status
from sqlmodel import Session
from typing import Generator
from .db import get_session
from .auth import get_current_user, verify_user_id_match

def get_current_active_user(current_user: str = Depends(get_current_user)) -> str:
    """
    Get the current active user from the JWT token
    """
    # For now, we just return the user_id since we're not maintaining user status
    return current_user

def verify_user_owns_resource(current_user_id: str = Depends(get_current_user)) -> str:
    """
    Verify that the current user has the right to access a resource
    This will be used as a dependency to ensure the user_id in the JWT matches the URL
    """
    # This function will be called with the user_id from JWT
    # The actual comparison with URL parameter will happen in the route
    return current_user_id
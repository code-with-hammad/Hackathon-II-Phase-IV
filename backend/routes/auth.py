from fastapi import APIRouter, HTTPException, status, Depends
from sqlmodel import Session, select
import os
from datetime import datetime, timedelta
from jose import JWTError, jwt
from typing import Optional
import uuid

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from db import get_session
from models import User, Task
from schemas.task import Task, TaskCreate, TaskUpdate

# Initialize router
router = APIRouter()

# Get the JWT secret from environment
SECRET_KEY = os.getenv("BETTER_AUTH_SECRET", "Kf9TRhkuFA1rOsM67u5fH8Wuy0LypejY")
ALGORITHM = "HS256"

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """
    Create a JWT access token
    """
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=30)

    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

from pydantic import BaseModel

class LoginRequest(BaseModel):
    email: str
    password: str

@router.post("/login")
def login_user(request: LoginRequest, session: Session = Depends(get_session)):
    """
    Login endpoint that verifies credentials and returns a JWT token
    """
    email = request.email
    password = request.password

    try:
        # Query for the user in the database
        statement = select(User).where(User.email == email)
        user = session.exec(statement).first()

        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )

        if not user.verify_password(password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )

        # Create access token with string user.id to ensure consistency
        access_token_expires = timedelta(minutes=30)
        access_token = create_access_token(
            data={"sub": str(user.id), "userId": str(user.id), "email": user.email},
            expires_delta=access_token_expires
        )

        return {
            "user_id": user.id,
            "email": user.email,
            "name": user.name or "",
            "token": access_token
        }
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        # Log the error for debugging
        import logging
        logging.error(f"Login error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred during login. Please try again."
        )

class SignupRequest(BaseModel):
    email: str
    password: str
    name: str = ""

@router.post("/signup")
def signup_user(request: SignupRequest, session: Session = Depends(get_session)):
    """
    Signup endpoint that creates a new user and returns a JWT token
    """
    email = request.email
    password = request.password
    name = request.name

    try:
        # Check if user already exists
        statement = select(User).where(User.email == email)
        existing_user = session.exec(statement).first()

        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="User with this email already exists"
            )

        # Hash the password
        hashed_password = User.hash_password(password)

        # Create new user (let the database auto-generate the ID)
        new_user = User(
            email=email,
            name=name,
            hashed_password=hashed_password
        )

        session.add(new_user)
        session.commit()
        session.refresh(new_user)

        # Create access token with string user.id to ensure consistency
        access_token_expires = timedelta(minutes=30)
        access_token = create_access_token(
            data={"sub": str(new_user.id), "userId": str(new_user.id), "email": new_user.email},
            expires_delta=access_token_expires
        )

        return {
            "user_id": new_user.id,
            "email": new_user.email,
            "name": new_user.name or "",
            "token": access_token
        }
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        # Log the error for debugging
        import logging
        logging.error(f"Signup error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred during signup. Please try again."
        )
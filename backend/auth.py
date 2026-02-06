from datetime import datetime, timedelta
from typing import Optional
from fastapi import HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from db import get_session
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize the security scheme
security = HTTPBearer()

# Get the JWT secret from environment
SECRET_KEY = os.getenv("BETTER_AUTH_SECRET", "Kf9TRhkuFA1rOsM67u5fH8Wuy0LypejY")
ALGORITHM = "HS256"

def verify_token(token: str) -> dict:
    """
    Verify the JWT token and return the payload
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

        # Check if token is expired
        exp = payload.get("exp")
        if exp:
            import time
            current_time = time.time()
            if current_time > exp:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Token has expired",
                    headers={"WWW-Authenticate": "Bearer"},
                )

        user_id = payload.get("userId")

        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials - missing user ID",
                headers={"WWW-Authenticate": "Bearer"},
            )

        # Convert to string if it's an integer (handle both int and str user IDs)
        if isinstance(user_id, int):
            user_id = str(user_id)
        elif not isinstance(user_id, str):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid user ID in token",
                headers={"WWW-Authenticate": "Bearer"},
            )

        # Update the payload with string user_id
        payload["userId"] = user_id
        return payload
    except JWTError as e:
        print(f"JWT Error: {str(e)}")  # Log the actual error for debugging
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials - invalid token format",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except Exception as e:
        print(f"Unexpected error in verify_token: {str(e)}")  # Log unexpected errors
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials - internal error",
            headers={"WWW-Authenticate": "Bearer"},
        )

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    """
    Get the current user from the JWT token
    """
    token = credentials.credentials
    payload = verify_token(token)
    user_id = payload.get("userId")

    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user_id

def verify_user_id_match(token_user_id: str, url_user_id: str) -> bool:
    """
    Verify that the user_id from the token matches the user_id in the URL
    """
    # Ensure both are strings for comparison, handling potential int/str mismatches
    token_str = str(token_user_id)
    url_str = str(url_user_id)

    # Compare as strings but also as integers to handle edge cases
    try:
        token_int = int(token_user_id)
        url_int = int(url_user_id)
        return token_int == url_int
    except ValueError:
        # If conversion to int fails, fall back to string comparison
        return token_str == url_str
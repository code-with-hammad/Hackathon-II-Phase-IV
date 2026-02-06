from fastapi import HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from typing import Optional
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize the security scheme
security = HTTPBearer()

# Get the JWT secret from environment
SECRET_KEY = os.getenv("BETTER_AUTH_SECRET", "Kf9TRhkuFA1rOsM67u5fH8Wuy0LypejY")
ALGORITHM = "HS256"

async def verify_jwt_token(token: str) -> dict:
    """
    Verify the JWT token and return the payload
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("userId")

        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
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
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

async def get_current_user_from_header(authorization: str) -> str:
    """
    Extract and validate the JWT token from the Authorization header
    """
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization header",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = authorization[len("Bearer "):]
    payload = await verify_jwt_token(token)
    user_id = payload.get("userId")

    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user_id

async def jwt_auth_middleware(request: Request, call_next):
    """
    Middleware to verify JWT token for protected routes
    This middleware can be applied to specific routes that require authentication
    """
    # List of public routes that don't require authentication
    public_routes = ["/docs", "/openapi.json", "/health", "/api/auth/"]

    # Check if the current route is public
    is_public_route = any(route in request.url.path for route in public_routes)

    if is_public_route:
        # Skip authentication for public routes
        response = await call_next(request)
        return response

    # For protected routes, verify the JWT token
    authorization = request.headers.get("Authorization")

    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authorization header is required",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_id = await get_current_user_from_header(authorization)

    # Add user_id to request state for use in route handlers
    request.state.user_id = user_id

    response = await call_next(request)
    return response

def verify_user_id_from_token_vs_request_path(token_user_id: str, request_user_id: str) -> bool:
    """
    Verify that the user_id from the token matches the user_id in the request path
    This is crucial for ensuring users can only access their own resources
    """
    # Ensure both are strings for comparison
    return str(token_user_id) == str(request_user_id)
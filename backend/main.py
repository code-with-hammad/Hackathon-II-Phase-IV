import sys
import os
# Add the backend directory to the Python path
backend_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, backend_dir)

from fastapi import FastAPI, Depends, HTTPException, status, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from db import engine
from models import create_db_and_tables
import routes.tasks
import routes.auth
import routes.chat
from sqlmodel import Session
import logging

# Set up basic logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan event handler to initialize the database
    """
    logger.info("Initializing database...")
    create_db_and_tables()
    logger.info("Database initialized successfully")
    yield
    logger.info("Shutting down...")

# Create the FastAPI app
app = FastAPI(
    title="Todo Backend API",
    description="API for the Phase II Todo Full-Stack Web Application backend",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware - configure for local development and production
# For development, allow all origins; for production use specific origin
if os.getenv("ENVIRONMENT") == "production":
    frontend_origin = os.getenv("FRONTEND_ORIGIN", "http://localhost:3000")
    origins = [frontend_origin]
else:
    # Allow all origins in development
    origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,  # Allow credentials (needed for Authorization header)
    allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS", "HEAD"],
    allow_headers=["*"],
    # Additional headers commonly used in modern applications
    expose_headers=["Access-Control-Allow-Origin", "Authorization", "Content-Length", "X-Total-Count"],
)

# Include the auth router
app.include_router(routes.auth.router, prefix="/auth", tags=["auth"])

# Include the tasks router
app.include_router(routes.tasks.router, prefix="/api", tags=["tasks"])

# Include the chat router
app.include_router(routes.chat.router, prefix="/api", tags=["chat"])

@app.get("/")
def read_root():
    return {"message": "Welcome to the Todo Backend API"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

# Debug endpoints for troubleshooting network errors
@app.get("/debug/token-validate")
async def debug_token_validate(request: Request):
    """Debug endpoint to test token validation"""
    auth_header = request.headers.get("authorization")
    if not auth_header:
        return {"valid": False, "error": "No authorization header"}

    if not auth_header.startswith("Bearer "):
        return {"valid": False, "error": "Invalid authorization header format"}

    token = auth_header[7:]  # Remove "Bearer " prefix

    # Verify the token
    try:
        from auth import verify_token
        payload = verify_token(token)
        user_id = payload.get("userId")
        return {"valid": True, "user_id": user_id, "payload": payload}
    except Exception as e:
        return {"valid": False, "error": str(e)}

@app.get("/debug/tasks-fetch/{user_id}")
async def debug_fetch_tasks(user_id: str, request: Request):
    """Debug endpoint to test task fetching with detailed logging"""
    logger.info(f"Debug fetch tasks called for user_id: {user_id}")

    try:
        # Verify token
        from auth import get_current_user
        current_user_id = await get_current_user(request)

        if current_user_id != user_id:
            raise HTTPException(status_code=403, detail="User ID mismatch")

        # Fetch tasks
        from services.task_service import get_tasks_by_user_id
        from db import get_session
        from sqlmodel import Session

        with Session(engine) as session:
            tasks = get_tasks_by_user_id(session, int(user_id))
            logger.info(f"Fetched {len(tasks)} tasks for user {user_id}")
            return {"tasks_count": len(tasks), "tasks": [task.dict() for task in tasks]}

    except Exception as e:
        logger.error(f"Debug fetch tasks error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Debug error: {str(e)}")

# Add global exception handlers
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    logger.error(f"Global exception: {exc}", exc_info=True)  # Include traceback
    from fastapi.responses import JSONResponse

    # Create response with CORS headers to prevent CORS errors on server errors
    response = JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )

    # Add CORS headers to error response
    origin = request.headers.get("origin")
    if origin:
        response.headers["Access-Control-Allow-Origin"] = origin
    else:
        response.headers["Access-Control-Allow-Origin"] = "*" if os.getenv("ENVIRONMENT") != "production" else os.getenv("FRONTEND_ORIGIN", "http://localhost:3000")

    response.headers["Access-Control-Allow-Credentials"] = "true"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, PATCH, OPTIONS, HEAD"
    response.headers["Access-Control-Allow-Headers"] = "*"

    return response


if __name__ == "__main__":
    import uvicorn
    # Get port from environment variable (for Hugging Face Spaces/Docker)
    port = int(os.getenv("PORT", 8000))
    # Bind to 0.0.0.0 for Docker/Hugging Face compatibility
    uvicorn.run(app, host="0.0.0.0", port=port)

# Specific exception handler for HTTPException to include CORS headers
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    logger.warning(f"HTTP exception: {exc.status_code} - {exc.detail}")
    from fastapi.responses import JSONResponse

    # Create response with CORS headers to prevent CORS errors on HTTP errors
    response = JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )

    # Add CORS headers to error response
    origin = request.headers.get("origin")
    if origin:
        response.headers["Access-Control-Allow-Origin"] = origin
    else:
        response.headers["Access-Control-Allow-Origin"] = "*" if os.getenv("ENVIRONMENT") != "production" else os.getenv("FRONTEND_ORIGIN", "http://localhost:3000")

    response.headers["Access-Control-Allow-Credentials"] = "true"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, PATCH, OPTIONS, HEAD"
    response.headers["Access-Control-Allow-Headers"] = "*"

    return response
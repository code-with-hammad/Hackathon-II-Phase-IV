import sys
import os
# Add the backend directory to the Python path
backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, backend_dir)

from fastapi import FastAPI, Depends, HTTPException, status, Request
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import routes.chat
from auth import get_current_user
import logging

# Set up basic logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan event handler for the chat server
    """
    logger.info("Starting chat server...")
    yield
    logger.info("Shutting down chat server...")

# Create the FastAPI app for chat
chat_app = FastAPI(
    title="Chat Backend API",
    description="API for the Phase III Chatbot backend (AI + MCP)",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware for chat server
# For development, allow all origins; for production use specific origin
if os.getenv("ENVIRONMENT") == "production":
    frontend_origin = os.getenv("FRONTEND_ORIGIN", "http://localhost:3000")
    origins = [frontend_origin]
else:
    # Allow all origins in development to support Next.js 16 (Turbopack)
    origins = ["*"]

chat_app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,  # Allow credentials (needed for Authorization header)
    allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"],
    allow_headers=["*"],
)

# Include the chat router
chat_app.include_router(routes.chat.router, prefix="/api", tags=["chat"])

@chat_app.get("/")
def read_root():
    return {"message": "Welcome to the Chat Backend API (Phase III)"}

@chat_app.get("/health")
def health_check():
    return {"status": "chat server healthy"}

# Add global exception handlers
@chat_app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    logger.error(f"Global exception in chat: {exc}")
    return HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail="Internal server error in chat service"
    )

# Create a startup script to run the chat server
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "chat_server:chat_app",
        host="0.0.0.0",
        port=8001,
        reload=True
    )
import uvicorn
import os
import sys
import logging
from dotenv import load_dotenv
import subprocess
import time

# Load environment variables
load_dotenv()

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def start_server():
    """
    Start the FastAPI server with proper configuration
    """
    try:
        logger.info("Starting the Todo Backend API server...")

        # Get port from environment or default to 8000
        port = int(os.getenv("PORT", 8000))
        host = os.getenv("HOST", "127.0.0.1")  # Changed to localhost for better compatibility

        logger.info(f"Server will start on {host}:{port}")

        # Create the database tables first
        logger.info("Initializing database...")
        try:
            from models import create_db_and_tables
            create_db_and_tables()
            logger.info("Database initialized successfully")
        except Exception as db_error:
            logger.error(f"Database initialization error: {db_error}")

        # Start the server with uvicorn
        uvicorn.run(
            "main:app",
            host=host,
            port=port,
            reload=os.getenv("ENVIRONMENT") != "production",  # Enable hot reload in development
            log_level="info",
            workers=1,  # For development, use 1 worker
            access_log=True
        )

    except KeyboardInterrupt:
        logger.info("Server shutdown requested by user")
        sys.exit(0)
    except ImportError as e:
        logger.error(f"Import error: {e}. Please make sure all dependencies are installed.")
        logger.info("Installing dependencies...")
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        logger.info("Dependencies installed. Restarting server...")
        time.sleep(2)
        start_server()
    except Exception as e:
        logger.error(f"Failed to start server: {str(e)}")
        logger.error("Make sure you're running this from the backend directory and all dependencies are installed.")
        logger.error("Run 'pip install -r requirements.txt' if dependencies are missing.")
        sys.exit(1)

if __name__ == "__main__":
    start_server()
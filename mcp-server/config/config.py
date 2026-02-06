# Configuration for the MCP (Model Context Protocol) Server

import os
from typing import Dict, Any

# MCP server configuration
MCP_SERVER_HOST = os.getenv("MCP_SERVER_HOST", "localhost")
MCP_SERVER_PORT = int(os.getenv("MCP_SERVER_PORT", "8001"))

# Database configuration for MCP tools
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://neondb_owner:npg_gLmc08oIVnfb@ep-withered-rice-a76zh84t-pooler.ap-southeast-2.aws.neon.tech/neondb?sslmode=require&channel_binding=require")

# OpenAI API configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Logging configuration
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# Tool configuration
TOOL_TIMEOUT = int(os.getenv("TOOL_TIMEOUT", "30"))  # Timeout in seconds
MAX_TOOL_CALLS_PER_REQUEST = int(os.getenv("MAX_TOOL_CALLS_PER_REQUEST", "10"))
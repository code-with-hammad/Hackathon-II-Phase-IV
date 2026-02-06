"""
MCP (Model Context Protocol) Server for the Todo AI Chatbot
This server hosts the MCP tools that the AI agent will use to perform operations
"""

import asyncio
from typing import Dict, Any, List
from pydantic import BaseModel
import uvicorn
import json
from fastapi import FastAPI, HTTPException
from config.config import MCP_SERVER_HOST, MCP_SERVER_PORT, LOG_LEVEL

app = FastAPI(title="MCP Server for Todo AI Chatbot", version="1.0.0")

# Import the MCP tools
from tools.add_task import add_task_tool
from tools.list_tasks import list_tasks_tool
from tools.complete_task import complete_task_tool
from tools.delete_task import delete_task_tool
from tools.update_task import update_task_tool

@app.get("/")
async def root():
    return {"message": "MCP Server for Todo AI Chatbot", "status": "running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "mcp-server"}

# Placeholder for tool registration endpoint
@app.post("/register-tool")
async def register_tool(tool_config: Dict[str, Any]):
    """
    Endpoint to register new tools with the MCP server
    """
    # This would typically store tool information in a registry
    return {"status": "registered", "tool_config": tool_config}

# Tool endpoints would be added dynamically based on registered tools
# For now, we'll just initialize the tools that are imported

if __name__ == "__main__":
    print(f"Starting MCP Server on {MCP_SERVER_HOST}:{MCP_SERVER_PORT}")
    uvicorn.run(
        "server:app",
        host=MCP_SERVER_HOST,
        port=MCP_SERVER_PORT,
        reload=True,
        log_level=LOG_LEVEL.lower()
    )
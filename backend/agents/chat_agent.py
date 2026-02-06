"""
Chat Agent: Cohere Agent to work with MCP tools
Purpose: Configure Cohere Agents SDK to work with MCP tools
"""

import cohere
import os
from typing import Dict, Any, List
from pydantic import BaseModel
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Cohere client
COHERE_API_KEY = os.getenv("COHERE_API_KEY")
if COHERE_API_KEY:
    co = cohere.Client(api_key=COHERE_API_KEY)
else:
    print("Warning: COHERE_API_KEY not found in environment variables")

class ChatAgentConfig(BaseModel):
    """Configuration for the chat agent"""
    model: str = "command-r-plus"  # Cohere's advanced model
    temperature: float = 0.7
    max_tokens: int = 1000

class ChatAgent:
    """
    Cohere Agent to work with MCP tools
    Purpose: Configure Cohere Agents SDK to work with MCP tools
    """

    def __init__(self, config: ChatAgentConfig = None):
        self.config = config or ChatAgentConfig()
        self.tools = self._get_available_tools()

    def _get_available_tools(self) -> List[Dict[str, Any]]:
        """
        Define the available tools that the agent can use
        These correspond to the MCP tools we've implemented
        """
        tools = [
            {
                "name": "add_task",
                "description": "Add a new task for the user",
                "parameter_definitions": {
                    "user_id": {"type": "str", "description": "The user's ID", "required": True},
                    "title": {"type": "str", "description": "The task title", "required": True},
                    "description": {"type": "str", "description": "The task description", "required": False}
                }
            },
            {
                "name": "list_tasks",
                "description": "List tasks for the user",
                "parameter_definitions": {
                    "user_id": {"type": "str", "description": "The user's ID", "required": True},
                    "status": {"type": "str", "description": "Filter by status: all, pending, or completed", "required": False}
                }
            },
            {
                "name": "complete_task",
                "description": "Mark a task as complete",
                "parameter_definitions": {
                    "user_id": {"type": "str", "description": "The user's ID", "required": True},
                    "task_id": {"type": "str", "description": "The task ID to mark as complete", "required": True}
                }
            },
            {
                "name": "delete_task",
                "description": "Delete a task",
                "parameter_definitions": {
                    "user_id": {"type": "str", "description": "The user's ID", "required": True},
                    "task_id": {"type": "str", "description": "The task ID to delete", "required": True}
                }
            },
            {
                "name": "update_task",
                "description": "Update a task's title or description",
                "parameter_definitions": {
                    "user_id": {"type": "str", "description": "The user's ID", "required": True},
                    "task_id": {"type": "str", "description": "The task ID to update", "required": True},
                    "title": {"type": "str", "description": "The new title", "required": False},
                    "description": {"type": "str", "description": "The new description", "required": False}
                }
            }
        ]
        return tools

    def process_message(self, user_message: str, user_id: str, conversation_context: List[Dict[str, str]] = None) -> Dict[str, Any]:
        """
        Process a user message and return a response using Cohere and MCP tools
        """
        if not COHERE_API_KEY:
            # Fallback response if API key is not configured
            return {
                "response": "I'm sorry, but I'm unable to process your request right now. The Cohere API key is not configured.",
                "tool_calls": [],
                "tool_responses": []
            }

        # Prepare the chat history
        chat_history = []

        # Add conversation context if provided
        if conversation_context:
            for msg in conversation_context:
                role = msg.get("role", "USER")
                # Convert role to Cohere format
                cohere_role = "USER" if role.lower() == "user" else "CHATBOT"

                chat_history.append({
                    "role": cohere_role,
                    "message": msg.get("content", "")
                })

        try:
            # Call Cohere API with tool calling
            response = co.chat(
                message=user_message,
                chat_history=chat_history,
                tools=self.tools,
                model=self.config.model,
                temperature=self.config.temperature,
                max_tokens=self.config.max_tokens
            )

            # Process the response
            tool_calls = getattr(response, 'tool_calls', [])

            # Execute tool calls if any
            tool_results = []
            if tool_calls:
                for tool_call in tool_calls:
                    function_name = tool_call.name
                    function_parameters = tool_call.parameters

                    # Add user_id to function args if not present
                    if "user_id" not in function_parameters:
                        function_parameters["user_id"] = user_id

                    # Import and execute the actual tool function
                    try:
                        # Import the actual tool module based on function_name
                        if function_name == "add_task":
                            from ..tools.add_task import add_task, AddTaskInput
                            tool_input = AddTaskInput(**function_parameters)
                            result = add_task(tool_input)
                        elif function_name == "list_tasks":
                            from ..tools.list_tasks import list_tasks, ListTasksInput
                            tool_input = ListTasksInput(**function_parameters)
                            result = list_tasks(tool_input)
                        elif function_name == "complete_task":
                            from ..tools.complete_task import complete_task, CompleteTaskInput
                            tool_input = CompleteTaskInput(**function_parameters)
                            result = complete_task(tool_input)
                        elif function_name == "delete_task":
                            from ..tools.delete_task import delete_task, DeleteTaskInput
                            tool_input = DeleteTaskInput(**function_parameters)
                            result = delete_task(tool_input)
                        elif function_name == "update_task":
                            from ..tools.update_task import update_task, UpdateTaskInput
                            tool_input = UpdateTaskInput(**function_parameters)
                            result = update_task(tool_input)
                        else:
                            # Unknown function - return error
                            result = {"error": f"Unknown function: {function_name}", "status": "error"}

                        # Format the result for Cohere
                        tool_result = {
                            "call": {"name": function_name, "parameters": function_parameters},
                            "outputs": [{"result": result.dict() if hasattr(result, 'dict') else result}]
                        }
                    except Exception as e:
                        # Handle tool execution errors
                        tool_result = {
                            "call": {"name": function_name, "parameters": function_parameters},
                            "outputs": [{"error": f"Tool execution failed: {str(e)}", "status": "error"}]
                        }

                    tool_results.append(tool_result)

            # If there are tool results, get a final response from the model
            if tool_results:
                # Get final response after tool execution
                final_response = co.chat(
                    message=user_message,
                    chat_history=chat_history + [{"role": "USER", "message": user_message}],
                    tools=self.tools,
                    tool_results=tool_results,
                    model=self.config.model,
                    temperature=self.config.temperature,
                    max_tokens=self.config.max_tokens
                )

                return {
                    "response": final_response.text,
                    "tool_calls": [tc.name for tc in tool_calls] if tool_calls else [],
                    "tool_responses": tool_results
                }
            else:
                return {
                    "response": response.text if response.text else "I processed your request.",
                    "tool_calls": [],
                    "tool_responses": []
                }

        except Exception as e:
            print(f"Error processing message: {str(e)}")
            return {
                "response": "I'm sorry, but I encountered an error processing your request.",
                "tool_calls": [],
                "tool_responses": []
            }

# Singleton instance
chat_agent = ChatAgent()
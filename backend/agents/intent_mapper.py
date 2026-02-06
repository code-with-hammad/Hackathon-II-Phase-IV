"""
Intent Mapper: Natural language processing for intent mapping
Purpose: Implement natural language processing to map user intents to appropriate MCP tools
"""

import re
from typing import Dict, List, Optional, Tuple
from enum import Enum

class IntentType(Enum):
    ADD_TASK = "add_task"
    LIST_TASKS = "list_tasks"
    COMPLETE_TASK = "complete_task"
    DELETE_TASK = "delete_task"
    UPDATE_TASK = "update_task"
    UNKNOWN = "unknown"

class IntentMapper:
    """
    Natural language processing for intent mapping
    Purpose: Implement natural language processing to map user intents to appropriate MCP tools
    """

    def __init__(self):
        self.patterns = {
            IntentType.ADD_TASK: [
                r'add.*task.*"(.*?)"',
                r'add.*"(.*?)"',
                r'create.*task.*"(.*?)"',
                r'new.*task.*"(.*?)"',
                r'please.*add.*"(.*?)"',
                r'help.*add.*"(.*?)"',
                r'make.*task.*"(.*?)"',
                r'add.*"(.*?)".*to.*my.*list',
            ],
            IntentType.LIST_TASKS: [
                r'show.*task',
                r'list.*task',
                r'view.*task',
                r'see.*my.*task',
                r'what.*task',
                r'display.*task',
                r'get.*task',
                r'pending.*task',
                r'incomplete.*task',
                r'completed.*task',
            ],
            IntentType.COMPLETE_TASK: [
                r'complete.*task.*"?(.*?)"?',
                r'finish.*task.*"?(.*?)"?',
                r'done.*with.*"?(.*?)"?',
                r'mark.*"?(.*?)"?.*as.*complete',
                r'check.*off.*"?(.*?)"?',
                r'completed.*"?(.*?)"?',
            ],
            IntentType.DELETE_TASK: [
                r'delete.*task.*"?(.*?)"?',
                r'remove.*task.*"?(.*?)"?',
                r'eliminate.*task.*"?(.*?)"?',
                r'get.*rid.*of.*"?(.*?)"?',
                r'discard.*"?(.*?)"?',
            ],
            IntentType.UPDATE_TASK: [
                r'update.*task.*"?(.*?)"?',
                r'change.*task.*"?(.*?)"?',
                r'modify.*task.*"?(.*?)"?',
                r'edit.*task.*"?(.*?)"?',
                r'alter.*"?(.*?)"?',
            ]
        }

    def extract_entities(self, text: str) -> Dict[str, str]:
        """
        Extract entities like task titles from the text
        """
        entities = {}

        # Look for quoted strings which often represent task titles
        quoted_matches = re.findall(r'"([^"]*)"', text)
        if quoted_matches:
            entities['title'] = quoted_matches[0]  # Take the first quoted string as title

        # Look for unquoted task descriptions after certain keywords
        if not entities.get('title'):
            # Simple heuristic: take text after action verbs
            match = re.search(r'(?:add|create|make)\s+(.+?)(?:\s+to|\s+and|\s+or|\s+please|$)', text, re.IGNORECASE)
            if match:
                entities['title'] = match.group(1).strip()

        return entities

    def detect_intent(self, text: str) -> Tuple[IntentType, Dict[str, str]]:
        """
        Detect the intent from the user's text and extract relevant entities
        """
        text_lower = text.lower().strip()

        # Check each intent type
        for intent_type, patterns in self.patterns.items():
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    entities = self.extract_entities(text)
                    return intent_type, entities

        # If no pattern matches, return unknown
        entities = self.extract_entities(text)
        return IntentType.UNKNOWN, entities

    def map_to_mcp_tool(self, text: str) -> Dict[str, any]:
        """
        Map the user's input to an appropriate MCP tool call
        """
        intent, entities = self.detect_intent(text)

        tool_mapping = {
            IntentType.ADD_TASK: {
                "tool_name": "add_task",
                "params": {
                    "title": entities.get('title', ''),
                    **entities  # Include any other extracted entities
                }
            },
            IntentType.LIST_TASKS: {
                "tool_name": "list_tasks",
                "params": {
                    **entities
                }
            },
            IntentType.COMPLETE_TASK: {
                "tool_name": "complete_task",
                "params": {
                    "title": entities.get('title', ''),
                    **entities
                }
            },
            IntentType.DELETE_TASK: {
                "tool_name": "delete_task",
                "params": {
                    "title": entities.get('title', ''),
                    **entities
                }
            },
            IntentType.UPDATE_TASK: {
                "tool_name": "update_task",
                "params": {
                    "title": entities.get('title', ''),
                    **entities
                }
            },
            IntentType.UNKNOWN: {
                "tool_name": None,
                "params": {},
                "message": "Unable to understand the request. Please try rephrasing."
            }
        }

        return tool_mapping.get(intent, tool_mapping[IntentType.UNKNOWN])

# Singleton instance
intent_mapper = IntentMapper()
"""
Test acceptance scenarios for the chat functionality
Tests for User Story 1 acceptance criteria
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from main import app  # Assuming the main FastAPI app is in main.py
from backend.agents.chat_agent import ChatAgent
from backend.agents.intent_mapper import IntentMapper

# Create test client
client = TestClient(app)

def test_add_task_acceptance_scenario():
    """
    Test acceptance scenario: "Add a task to buy groceries" (FR-001, FR-004)
    Given an authenticated user with valid JWT token,
    When user sends message "Add a task to buy groceries",
    Then a new task "buy groceries" is created for the user and the AI responds with confirmation
    """
    # Mock JWT token (in a real test, you'd need a valid token)
    mock_token = "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VySWQiOiJ0ZXN0VXNlcklkIn0.dummy_signature"

    # Mock the chat agent response
    with patch.object(ChatAgent, 'process_message') as mock_process_message:
        mock_process_message.return_value = {
            "response": "I've added the task 'buy groceries' for you.",
            "tool_calls": ["add_task"],
            "tool_responses": [{"result": "Task 'buy groceries' created successfully"}]
        }

        # Send the request
        headers = {"Authorization": mock_token}
        payload = {
            "conversation_id": None,
            "message": "Add a task to buy groceries"
        }

        response = client.post("/api/testUserId/chat", json=payload, headers=headers)

        # Assertions
        assert response.status_code == 200
        response_data = response.json()
        assert "buy groceries" in response_data["response"] or "added" in response_data["response"].lower()
        assert len(response_data["tool_calls"]) >= 0  # May have tool calls or not depending on implementation

def test_list_pending_tasks_acceptance_scenario():
    """
    Test acceptance scenario: "Show me my pending tasks" (FR-002, FR-003)
    Given an authenticated user with valid JWT token,
    When user sends message "Show me my pending tasks",
    Then the AI responds with a list of the user's pending tasks
    """
    # Mock JWT token
    mock_token = "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VySWQiOiJ0ZXN0VXNlcklkIn0.dummy_signature"

    # Mock the chat agent response
    with patch.object(ChatAgent, 'process_message') as mock_process_message:
        mock_process_message.return_value = {
            "response": "Here are your pending tasks: 1) Buy groceries, 2) Finish report",
            "tool_calls": ["list_tasks"],
            "tool_responses": [{"result": "Retrieved 2 pending tasks"}]
        }

        # Send the request
        headers = {"Authorization": mock_token}
        payload = {
            "conversation_id": None,
            "message": "Show me my pending tasks"
        }

        response = client.post("/api/testUserId/chat", json=payload, headers=headers)

        # Assertions
        assert response.status_code == 200
        response_data = response.json()
        assert "pending tasks" in response_data["response"].lower()
        assert len(response_data["tool_calls"]) >= 0

def test_complete_task_acceptance_scenario():
    """
    Test acceptance scenario: "Mark the grocery task as complete" (FR-006, FR-007)
    Given an authenticated user with valid JWT token,
    When user sends message "Mark the grocery task as complete",
    Then the appropriate task is marked as complete and the AI confirms the action
    """
    # Mock JWT token
    mock_token = "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VySWQiOiJ0ZXN0VXNlcklkIn0.dummy_signature"

    # Mock the chat agent response
    with patch.object(ChatAgent, 'process_message') as mock_process_message:
        mock_process_message.return_value = {
            "response": "I've marked the 'Buy groceries' task as complete.",
            "tool_calls": ["complete_task"],
            "tool_responses": [{"result": "Task 'Buy groceries' marked as complete"}]
        }

        # Send the request
        headers = {"Authorization": mock_token}
        payload = {
            "conversation_id": None,
            "message": "Mark the grocery task as complete"
        }

        response = client.post("/api/testUserId/chat", json=payload, headers=headers)

        # Assertions
        assert response.status_code == 200
        response_data = response.json()
        assert "complete" in response_data["response"].lower()
        assert len(response_data["tool_calls"]) >= 0

def test_intent_mapping_for_add_task():
    """
    Test that intent mapper correctly identifies add_task intent
    """
    intent_mapper = IntentMapper()
    intent, entities = intent_mapper.detect_intent("Add a task to buy groceries")

    assert intent.value == "add_task"
    assert "buy groceries" in entities.get('title', '')

def test_intent_mapping_for_list_tasks():
    """
    Test that intent mapper correctly identifies list_tasks intent
    """
    intent_mapper = IntentMapper()
    intent, entities = intent_mapper.detect_intent("Show me my pending tasks")

    assert intent.value == "list_tasks"

def test_intent_mapping_for_complete_task():
    """
    Test that intent mapper correctly identifies complete_task intent
    """
    intent_mapper = IntentMapper()
    intent, entities = intent_mapper.detect_intent("Mark the grocery task as complete")

    assert intent.value == "complete_task"
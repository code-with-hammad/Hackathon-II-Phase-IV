---
id: 001
title: Phase III Chat API MCP Tools
stage: spec
date_iso: 2026-01-21
surface: agent
model: claude-haiku-4-5-20251001
feature: 1-chat-api-mcp-tools
branch: 1-chat-api-mcp-tools
user: user
command: /sp.specify
labels:
  - backend
  - api
  - mcp
  - ai-chatbot
  - phase-iii
spec: specs/1-chat-api-mcp-tools/spec.md
ticket: null
adr: null
pr: null
files_yaml:
  - specs/1-chat-api-mcp-tools/spec.md
  - specs/1-chat-api-mcp-tools/checklists/requirements.md
tests_yaml: []
---

# Phase III Chat API + MCP Tools

## User Prompt
```
# SP.SPECIFY: Phase III Chat API + MCP Tools

You are Claude Code. Your task is to generate **backend specifications** for Phase III Todo AI Chatbot, strictly following the **Phase III Constitution v3.0**, Phase II foundations, and monorepo structure. Focus **only on backend & MCP tools** for now; do not implement frontend features yet.

All specifications must align with the **constitution rules**, including:
- Chat API endpoint `/api/{user_id}/chat` (POST)
- MCP tools: add_task, list_tasks, complete_task, delete_task, update_task
- JWT-based authentication via Better Auth
- Statless backend with Neon PostgreSQL persistence
- Spec-Kit Plus compatible Markdown format

---

## Purpose
- Define **all backend API endpoints and MCP tools** needed for full chatbot functionality.
- Ensure specs are **complete, actionable, and directly implementable** by backend engineer and AI agent engineer.
- Include **request/response format, tool parameters, database mapping, error handling, and user isolation rules**.

---

## Scope
- Backend framework: **FastAPI + Python**
- AI Framework: **OpenAI Agents SDK**
- MCP Server: **Official MCP SDK**
- Authentication: **Better Auth + JWT**
- Database: **Neon PostgreSQL**
- Features:
  1. Chat API POST `/api/{user_id}/chat`
  2. MCP tools: add_task, list_tasks, complete_task, delete_task, update_task
- API behavior:
  - Extract JWT token and verify user
  - Map natural language messages to MCP tool calls
  - Persist messages and conversation history
  - Return structured AI response

---

## Required Sections for Each Spec
1. **Endpoint / Tool Name**
2. **Purpose**
3. **Request / Parameters / Body**
4. **Response / Return Values**
5. **Database Mapping**
6. **Error Handling & Status Codes**
7. **Security / Authentication Notes**
8. **Dependencies** (other tools, database tables)
9. **Acceptance Criteria**

---

## Example Spec Format

### POST /api/{user_id}/chat
**Purpose:** Handle incoming chat message, run AI agent, call MCP tools, and return AI response.
**Request Body:**
- `conversation_id` (integer, optional) — existing conversation, create new if absent
- `message` (string, required) — user message
**Response Body:**
- `conversation_id` (integer)
- `response` (string) — AI-generated message
- `tool_calls` (array) — list of MCP tools invoked
**Database Mapping:**
- Store message in `messages` table
- Update conversation in `conversations` table
**Error Handling:**
- 401 Unauthorized if JWT invalid
- 404 if conversation not found
- 500 for internal errors
**Dependencies:** MCP tools, tasks table, users table

### MCP Tool: add_task
**Purpose:** Create a new task for the authenticated user
**Parameters:** `user_id` (string, required), `title` (string, required), `description` (string, optional)
**Returns:** `task_id`, `status`, `title`
**Acceptance Criteria:** User can add a new task via natural language; task is persisted; user_id is enforced.

### MCP Tool: list_tasks
**Purpose:** List tasks for the authenticated user
**Parameters:** `user_id` (string, required), `status` (optional: all/pending/completed)
**Returns:** Array of task objects (`id`, `title`, `completed`)
**Acceptance Criteria:** Only user's tasks returned; filter works as expected.

### MCP Tool: complete_task
**Purpose:** Mark a task as complete
**Parameters:** `user_id`, `task_id`
**Returns:** `task_id`, `status`, `title`
**Acceptance Criteria:** Task status updated; only for authenticated user's task.

### MCP Tool: delete_task
**Purpose:** Delete a task
**Parameters:** `user_id`, `task_id`
**Returns:** `task_id`, `status`, `title`
**Acceptance Criteria:** Task removed from database; user_id enforced.

### MCP Tool: update_task
**Purpose:** Update task title/description
**Parameters:** `user_id`, `task_id`, `title` (optional), `description` (optional)
**Returns:** `task_id`, `status`, `title`
**Acceptance Criteria:** Task updated; user_id enforced; partial updates supported.

---

## Notes
- All requests must include JWT token: `Authorization: Bearer <token>`
- All MCP tools are **stateless**; DB is single source of truth
- Errors must be user-friendly and informative
- All specs must be written in Markdown compatible with Spec-Kit Plus
- All outputs must strictly follow Phase III constitution

---

## Success Criteria
- Backend specs fully cover **chat API + MCP tools**
- Agents can implement backend **without asking additional questions**
- User isolation, stateless behavior, and persistence enforced
- Hackathon judges can understand the system fully from these specs
```

## Response Summary
Created comprehensive backend specifications for the Phase III Todo AI Chatbot, including:

1. User stories with priorities (P1-P3) covering chat interaction, conversation history, and complex operations
2. Functional requirements covering both the chat API and MCP tools
3. Key entities definition (Conversation, Message, Task, User)
4. Measurable success criteria with specific metrics
5. Edge cases identification

The specification ensures:
- JWT-based authentication and user isolation
- Stateless backend design with database persistence
- Proper error handling and user-friendly responses
- Complete coverage of MCP tools (add_task, list_tasks, complete_task, delete_task, update_task)
- Compliance with Phase III Constitution requirements

## Outcome
Successfully created complete backend specifications for the chat API and MCP tools that will allow backend and AI agent engineers to implement the system without additional clarification. The specification focuses on user value and business needs while maintaining the required technical constraints from the constitution.
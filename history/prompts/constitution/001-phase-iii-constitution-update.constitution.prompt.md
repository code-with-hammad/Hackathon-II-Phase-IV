---
id: 001
title: Phase III Constitution Update
stage: constitution
date_iso: 2026-01-21
surface: agent
model: claude-haiku-4-5-20251001
feature: phase-iii-chatbot
branch: 1-backend-todo-api
user: user
command: /sp.constitution
labels:
  - constitution
  - phase-iii
  - chatbot
  - mcp
  - ai-agents
spec: null
ticket: null
adr: null
pr: null
files_yaml:
  - .specify/memory/constitution.md
tests_yaml: []
---

# Phase III Constitution Update

## User Prompt
```
# SP.CONSTITUTION — Phase III: Todo AI Chatbot
Version: v3.0
Date: January 21, 2026

You are Claude Code operating under Spec-Kit Plus.

Your task is to generate the official **Phase III Constitution** for the Todo Application, which introduces an AI-powered chatbot integrated into the existing Phase II full-stack system.

This constitution is the **highest authority document** for Phase III and governs all agents, specs, plans, tools, and implementations. Every future decision must strictly comply with this document.

--------------------------------------------------
## 1. Project Overview

Phase III evolves the Todo application by adding an **AI Chatbot** that allows authenticated users to manage their tasks using natural language.

The chatbot:
- Is fully integrated with the existing Phase II backend and database
- Operates via OpenAI Agents SDK
- Uses MCP (Model Context Protocol) tools for all task operations
- Is completely stateless at the backend level
- Preserves conversation continuity using Neon PostgreSQL

No existing Phase II functionality is modified or duplicated.

--------------------------------------------------
## 2. Core Objectives

- Enable natural language interaction with user tasks
- Maintain strict user isolation and security
- Ensure full statelessness and scalability
- Enforce agentic, spec-driven development
- Be transparent and explainable for hackathon judging

--------------------------------------------------
## 3. System Architecture (High-Level)

Components:
- Chat UI (Next.js, ChatKit-style interface)
- FastAPI Chat Backend (stateless)
- OpenAI Agents SDK
- MCP Server (tool execution layer)
- Neon PostgreSQL (single source of truth)

Flow:
User → Chat UI → Chat API → AI Agent → MCP Tools → Database → Response

--------------------------------------------------
## 4. Stateless Conversation Model

- No in-memory server state is allowed
- Every chat request:
  - Loads conversation history from database
  - Executes AI agent
  - Persists new messages
  - Returns final response
- System must survive server restarts without data loss

--------------------------------------------------
## 5. MCP Tool Governance

- All task operations MUST occur via MCP tools
- No direct database access by AI agent
- MCP tools must:
  - Be stateless
  - Be schema-defined
  - Enforce authenticated user_id
  - Perform CRUD via database only

--------------------------------------------------
## 6. Authentication & Security

- Authentication uses Better Auth + JWT (Phase II)
- JWT must be validated on every chat request
- user_id extracted from JWT is the ONLY identity source
- Cross-user data access is strictly forbidden

--------------------------------------------------
## 7. Agent Roles (Authoritative)

- chat-architecture-planner: system design authority
- mcp-tool-designer: MCP tool specifications
- ai-agent-engineer: AI behavior and tool usage
- chat-backend-engineer: API orchestration
- chat-frontend-engineer: chat UI
- integration-tester-ai: validation and testing

Agents may NOT exceed their defined scope.

--------------------------------------------------
## 8. Spec-Kit Plus Governance

Development order is mandatory:
1. constitution
2. specs
3. plan
4. tasks
5. implementation
6. testing

All work must be spec-first and agent-driven.
Manual coding is strictly prohibited.

--------------------------------------------------
## 9. Database Model (Authoritative)

Tables:
- users (existing)
- tasks (existing)
- conversations
- messages

Neon PostgreSQL is the ONLY persistence layer.

--------------------------------------------------
## 10. Non-Functional Requirements

- Scalability (stateless backend)
- Security by design
- Clear error handling
- Observability via logs
- Clean, maintainable structure

--------------------------------------------------
## 11. Constraints

❌ No manual coding
❌ No in-memory server state
❌ No frontend business logic
❌ No agent bypassing MCP tools

✅ MCP-only task execution
✅ JWT-based user isolation
✅ Spec-Kit Plus compliance

--------------------------------------------------
## 12. Deliverables & Success Criteria

Success is achieved when:
- Users can manage todos via chat
- All operations use MCP tools
- Conversations persist across restarts
- System is secure and stateless
- Hackathon judges can understand the system without reading code

This constitution is FINAL and MUST be followed by all Phase III agents.
```

## Response Summary
Updated the Phase II constitution to create the Phase III constitution for the Todo AI Chatbot. The updated constitution includes:

1. Enhanced core principles to include MCP tool governance, stateless conversation model, and AI agent integration requirements
2. Updated technology stack to include OpenAI Agents SDK and MCP Server
3. Expanded API contracts to include chat endpoints
4. Enhanced database model to include conversations and messages tables
5. Added agent roles and responsibilities for Phase III
6. Updated non-functional requirements to include AI-specific considerations
7. Added hard constraints prohibiting manual coding, in-memory state, and bypassing MCP tools

The constitution maintains backward compatibility with Phase II security requirements while adding new requirements specific to the AI chatbot functionality.

## Outcome
Successfully updated the project constitution to version 3.0.0, transforming it from a Phase II multi-user todo application constitution to a Phase III AI chatbot constitution. The new constitution maintains all previous security and isolation requirements while adding new governance for MCP tools, AI agents, and stateless conversation management.
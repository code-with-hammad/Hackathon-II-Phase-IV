---
id: 1
title: Backend API Spec for Todo App
stage: spec
date: 2026-01-09
surface: agent
model: claude-haiku-4-5-20251001
feature: backend-todo-api
branch: 1-backend-todo-api
user: unknown
command: /sp.specify
labels:
  - specification
  - backend
  - api
  - todo-app
  - jwt-auth
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - specs/backend-todo-api/spec.md
  - specs/api/todo-backend-api-spec.md
  - specs/database/todo-database-spec.md
  - specs/backend-todo-api/checklists/requirements.md
tests: []
---

# PHR-1: Backend API Spec for Todo App

## Prompt Text

SP.SPECIFY: Backend Implementation for Phase II Todo Full-Stack Web Application

You are Claude Code. Generate complete backend specifications for the Phase II Todo Full-Stack Web Application. You MUST strictly follow constitution.md v2.0, the monorepo structure, and the agentic workflow.

Focus ONLY on backend. Frontend already exists and must integrate successfully with this backend. Do NOT include frontend logic.

NO manual coding is allowed. Output must be Spec-Kit Plus compatible and fully actionable by the backend engineer agent.

ENVIRONMENT CONFIGURATION (MANDATORY)

DATABASE_URL=postgresql://neondb_owner:npg_gLmc08oIVnfb@ep-withered-rice-a76zh84t-pooler.ap-southeast-2.aws.neon.tech/neondb?sslmode=require&channel_binding=require
BETTER_AUTH_SECRET=Kf9TRhkuFA1rOsM67u5fH8Wuy0LypejY
BETTER_AUTH_URL=http://localhost:3000

TECH STACK (STRICT)

Backend Framework: FastAPI
Language: Python 3.11+
ORM: SQLModel
Database: Neon Serverless PostgreSQL
Authentication: JWT (issued by Better Auth, verified in FastAPI)
API Style: REST (JSON)

PURPOSE

Define all backend behavior required for Phase II.
Ensure secure multi-user task management.
Enforce JWT authentication and strict user isolation.
Provide seamless integration with the Next.js frontend.
Deliver production-quality backend architecture suitable for hackathon evaluation.

API BASE

All routes MUST be under:

/api

REQUIRED REST ENDPOINTS

GET /api/{user_id}/tasks
POST /api/{user_id}/tasks
GET /api/{user_id}/tasks/{id}
PUT /api/{user_id}/tasks/{id}
DELETE /api/{user_id}/tasks/{id}
PATCH /api/{user_id}/tasks/{id}/complete

AUTHENTICATION & SECURITY (CRITICAL)

Frontend sends JWT token in header:
Authorization: Bearer <token>

Backend MUST:

Extract token

Verify signature using BETTER_AUTH_SECRET

Decode JWT payload

Extract user_id

Rules:

JWT user_id MUST match user_id in URL

Mismatch → 403 Forbidden

Missing or invalid token → 401 Unauthorized

ALL endpoints require authentication

Enforce user-level data isolation on every query

DATABASE SCHEMA (SQLMODEL)

Task Table:

id: integer (primary key)

user_id: string (indexed)

title: string (1–200 chars, required)

description: text (optional)

completed: boolean (default false)

created_at: datetime

updated_at: datetime

Indexes:

user_id

completed

BACKEND FILE STRUCTURE

backend/
main.py
db.py
models.py
auth.py
dependencies.py
routes/tasks.py
schemas/task.py

SPEC REQUIREMENTS FOR EACH MODULE

For every backend module, generate specs containing:

Component Name

Purpose

Responsibilities

Public Functions / Routes

Request Models

Response Models

Security Rules

Database Operations

Error Handling

Frontend Integration Notes

Acceptance Criteria

ERROR HANDLING RULES

Return proper HTTP status codes:
200 OK
201 Created
400 Bad Request
401 Unauthorized
403 Forbidden
404 Not Found

Errors MUST return JSON responses with clear messages.

NON-FUNCTIONAL REQUIREMENTS

PEP8 compliant

Modular architecture

Type-safe models

Secure by default

High performance

Ready for Phase III (chatbot integration)

DELIVERABLES

Generate Spec-Kit Plus compatible specification files under:

/specs/api
/specs/database

SUCCESS CRITERIA

Backend runs independently.
Frontend integrates without changes.
JWT authentication enforced everywhere.
Tasks fully isolated per user.
Neon PostgreSQL correctly used.
Hackathon-grade quality.

END OF SP.SPEC

## Response Text

Generated complete backend specifications for Phase II Todo Full-Stack Web Application, including main spec, API spec, and database spec with proper JWT authentication and user isolation.

## Outcome & Impact

Created comprehensive backend specifications for the todo application with secure JWT authentication, user isolation, and complete API documentation.

## Tests Summary

none

## Files Summary

- specs/backend-todo-api/spec.md
- specs/api/todo-backend-api-spec.md
- specs/database/todo-database-spec.md
- specs/backend-todo-api/checklists/requirements.md

## Next Prompts

/sp.plan to create implementation plan

## Reflection Note

Successfully created comprehensive backend specifications with proper security considerations for JWT authentication and user data isolation.

## Evaluation

Failure modes observed: None
Next experiment to improve prompt quality: None needed
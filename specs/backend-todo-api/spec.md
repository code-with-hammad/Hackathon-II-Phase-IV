# Feature Specification: Backend Implementation for Phase II Todo Full-Stack Web Application

**Feature Branch**: `1-backend-todo-api`
**Created**: 2026-01-09
**Status**: Draft
**Input**: User description: "SP.SPECIFY: Backend Implementation for Phase II Todo Full-Stack Web Application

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
Hackathon-grade quality."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Secure Task Management (Priority: P1)

As a registered user, I want to securely manage my personal tasks through a REST API so that I can create, read, update, and delete my tasks while ensuring that I can only access my own data.

**Why this priority**: This is the core functionality of the todo application. Without secure task management, the application has no value.

**Independent Test**: Can be fully tested by authenticating with a JWT token and performing CRUD operations on tasks. The system should enforce user isolation and prevent access to other users' tasks.

**Acceptance Scenarios**:

1. **Given** a valid JWT token for user A, **When** making a GET request to `/api/{user_A_id}/tasks`, **Then** the response contains only tasks belonging to user A
2. **Given** a valid JWT token for user A and a task owned by user A, **When** making a PUT request to `/api/{user_A_id}/tasks/{task_id}`, **Then** the task is updated successfully
3. **Given** a valid JWT token for user A and a task owned by user B, **When** making a GET request to `/api/{user_A_id}/tasks/{task_B_id}`, **Then** the system returns a 403 Forbidden error

---

### User Story 2 - Task Completion Tracking (Priority: P2)

As a user, I want to be able to mark my tasks as complete or incomplete so that I can track my progress and organize my workload effectively.

**Why this priority**: Task completion is essential for the core todo functionality and allows users to track their productivity.

**Independent Test**: Can be fully tested by authenticating and using the PATCH endpoint to update the completion status of a task.

**Acceptance Scenarios**:

1. **Given** a valid JWT token for user A and an existing task owned by user A, **When** making a PATCH request to `/api/{user_A_id}/tasks/{task_id}/complete` with completion status, **Then** the task completion status is updated successfully

---

### User Story 3 - Task Creation and Validation (Priority: P3)

As a user, I want to create new tasks with proper validation so that I can maintain organized and accurate task information.

**Why this priority**: Task creation is fundamental to the todo application and requires proper validation to maintain data integrity.

**Independent Test**: Can be fully tested by authenticating and using the POST endpoint to create tasks with various validation scenarios.

**Acceptance Scenarios**:

1. **Given** a valid JWT token for user A and valid task data, **When** making a POST request to `/api/{user_A_id}/tasks`, **Then** a new task is created successfully
2. **Given** a valid JWT token for user A and invalid task data (empty title), **When** making a POST request to `/api/{user_A_id}/tasks`, **Then** the system returns a 400 Bad Request error

---

### Edge Cases

- What happens when a user attempts to access another user's tasks using their own user ID in the URL but with a different user's JWT token? The system should return 403 Forbidden.
- How does the system handle expired JWT tokens? The system should return 401 Unauthorized.
- What happens when a user tries to access a non-existent task? The system should return 404 Not Found.
- How does the system handle concurrent updates to the same task? The system should handle this gracefully with appropriate locking mechanisms.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide REST API endpoints under `/api` for task management operations
- **FR-002**: System MUST authenticate all requests using JWT tokens in the Authorization header
- **FR-003**: System MUST verify JWT signatures using the BETTER_AUTH_SECRET
- **FR-004**: System MUST extract user_id from JWT payload and compare it with the user_id in the URL
- **FR-005**: System MUST enforce user-level data isolation on every query to prevent unauthorized access
- **FR-006**: System MUST return 401 Unauthorized for missing or invalid tokens
- **FR-007**: System MUST return 403 Forbidden when JWT user_id does not match URL user_id
- **FR-008**: System MUST support GET /api/{user_id}/tasks to retrieve all tasks for a specific user
- **FR-009**: System MUST support POST /api/{user_id}/tasks to create new tasks for a specific user
- **FR-010**: System MUST support GET /api/{user_id}/tasks/{id} to retrieve a specific task for a user
- **FR-011**: System MUST support PUT /api/{user_id}/tasks/{id} to update a specific task for a user
- **FR-012**: System MUST support DELETE /api/{user_id}/tasks/{id} to delete a specific task for a user
- **FR-013**: System MUST support PATCH /api/{user_id}/tasks/{id}/complete to update the completion status of a specific task
- **FR-014**: System MUST store tasks in a PostgreSQL database with id, user_id, title, description, completed, created_at, and updated_at fields
- **FR-015**: System MUST validate task titles to be between 1-200 characters
- **FR-016**: System MUST return appropriate HTTP status codes (200, 201, 400, 401, 403, 404)
- **FR-017**: System MUST return JSON error responses with clear messages for all error conditions

### Key Entities

- **Task**: Represents a user's task with properties including id, user_id, title, description, completion status, and timestamps
- **User**: Represents a registered user identified by user_id, with associated tasks
- **JWT Token**: Authentication mechanism containing user identity information used to verify access rights

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Backend API handles all required endpoints (GET, POST, PUT, DELETE, PATCH) for task management with proper authentication
- **SC-002**: System enforces JWT authentication and user isolation with 100% accuracy - users cannot access other users' tasks
- **SC-003**: All API endpoints return appropriate HTTP status codes and JSON responses as specified
- **SC-004**: Database schema supports efficient querying with proper indexing on user_id and completion status
- **SC-005**: System integrates seamlessly with existing frontend without requiring changes to frontend code
- **SC-006**: Backend achieves hackathon-grade quality with clean, maintainable code following PEP8 standards
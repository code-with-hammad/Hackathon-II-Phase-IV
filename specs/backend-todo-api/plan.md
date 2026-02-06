# Implementation Plan: Backend Implementation for Phase II Todo Full-Stack Web Application

**Branch**: `1-backend-todo-api` | **Date**: 2026-01-09 | **Spec**: [link](../specs/backend-todo-api/spec.md)
**Input**: Feature specification from `/specs/backend-todo-api/spec.md`

**Note**: This template is filled in by the `/sp.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Implementation of a secure, production-ready FastAPI backend for the Phase II Todo Full-Stack Web Application with JWT authentication, Neon PostgreSQL integration, and strict user isolation following the multi-user security by design principle from the constitution.

## Technical Context

**Language/Version**: Python 3.11+
**Primary Dependencies**: FastAPI, SQLModel, python-jose, psycopg2-binary
**Storage**: Neon Serverless PostgreSQL
**Testing**: pytest
**Target Platform**: Linux server
**Project Type**: web
**Performance Goals**: <200ms p95 latency for task operations
**Constraints**: <200ms p95 latency, proper JWT validation, strict user isolation
**Scale/Scope**: 10k users, multi-tenant task management

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

All implementation must comply with the Phase II Constitution:
- Spec-first development: Following the approved specification
- Multi-user security by design: Enforcing user isolation on all endpoints
- JWT authentication bridge: Using Better Auth issued tokens with shared secret
- Clean code & modularity: Following PEP 8, type hints, and modular design
- RESTful API with explicit contracts: Following defined endpoints and error taxonomy
- Persistent storage with Neon PostgreSQL: Using SQLModel ORM with Neon

## Project Structure

### Documentation (this feature)

```text
specs/backend-todo-api/
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output (/sp.plan command)
├── data-model.md        # Phase 1 output (/sp.plan command)
├── quickstart.md        # Phase 1 output (/sp.plan command)
├── contracts/           # Phase 1 output (/sp.plan command)
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root)

```text
backend/
├── main.py
├── db.py
├── models.py
├── auth.py
├── dependencies.py
├── routes/
│   └── tasks.py
└── schemas/
    └── task.py
```

**Structure Decision**: Backend web application following the required structure from the specification with FastAPI application, database connection, authentication module, dependencies, route handlers, and request/response schemas.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| [None] | [No violations identified] | [All requirements align with constitution] |

## Implementation Plan

### Task 1: Project & Environment Setup
**Description**: Set up the backend project structure and configure environment variables
**Dependencies**: None
**Implementation Steps**:
1. Create backend directory structure with required files
2. Set up requirements.txt with FastAPI, SQLModel, python-jose, and other dependencies
3. Configure environment variables for database connection and JWT secret
4. Initialize basic FastAPI application structure
**Expected Outcome**: Backend project structure is created with proper configuration
**Priority**: High

### Task 2: Database Connection (Neon PostgreSQL)
**Description**: Implement database connection using Neon PostgreSQL with SQLModel
**Dependencies**: Project & Environment Setup
**Implementation Steps**:
1. Create db.py with database engine and session setup
2. Configure connection to Neon PostgreSQL using DATABASE_URL
3. Implement get_session dependency for FastAPI
4. Test database connectivity
**Expected Outcome**: Database connection established and ready for use
**Priority**: High

### Task 3: SQLModel Schema & Migrations
**Description**: Define Task model using SQLModel with proper fields and constraints
**Dependencies**: Database Connection
**Implementation Steps**:
1. Create models.py with Task model definition
2. Define fields: id (int, PK), user_id (str, indexed), title (str, 1-200 chars), description (text, optional), completed (bool, default False), created_at (datetime), updated_at (datetime)
3. Add proper indexing for user_id and completed fields
4. Implement database initialization in main.py
**Expected Outcome**: Task model defined with proper schema and indexes
**Priority**: High

### Task 4: JWT Verification Middleware
**Description**: Implement JWT authentication middleware to verify tokens from Better Auth
**Dependencies**: Project & Environment Setup
**Implementation Steps**:
1. Create auth.py module for JWT handling
2. Implement JWT token extraction from Authorization header
3. Verify JWT signature using BETTER_AUTH_SECRET
4. Decode JWT payload and extract user_id
5. Create function to verify user_id matches URL parameter
**Expected Outcome**: JWT verification functions available for protecting endpoints
**Priority**: High

### Task 5: Dependency Injection (Auth & DB)
**Description**: Create dependency injection functions for authentication and database access
**Dependencies**: JWT Verification Middleware, Database Connection
**Implementation Steps**:
1. Create dependencies.py module
2. Implement get_current_user dependency that verifies JWT and extracts user_id
3. Create dependency to ensure JWT user_id matches URL user_id
4. Integrate database session dependency with auth dependency
**Expected Outcome**: Ready-to-use dependencies for securing endpoints
**Priority**: High

### Task 6: API Validation & Response Models
**Description**: Define Pydantic schemas for request and response validation
**Dependencies**: None
**Implementation Steps**:
1. Create schemas/task.py with Pydantic models
2. Define TaskBase, TaskCreate, TaskUpdate, and Task schemas
3. Add proper validation for title length (1-200 chars)
4. Include all required fields with proper types and defaults
**Expected Outcome**: Request/response validation schemas ready for use
**Priority**: Medium

### Task 7: Task CRUD API Routes
**Description**: Implement all required REST endpoints for task management
**Dependencies**: All previous tasks
**Implementation Steps**:
1. Create routes/tasks.py with all required endpoints
2. Implement GET /api/{user_id}/tasks to retrieve user's tasks
3. Implement POST /api/{user_id}/tasks to create new tasks
4. Implement GET /api/{user_id}/tasks/{id} to retrieve specific task
5. Implement PUT /api/{user_id}/tasks/{id} to update task
6. Implement DELETE /api/{user_id}/tasks/{id} to delete task
7. Implement PATCH /api/{user_id}/tasks/{id}/complete to update completion status
**Expected Outcome**: All required API endpoints implemented and secured
**Priority**: High

### Task 8: User Isolation Enforcement
**Description**: Ensure all database queries are filtered by authenticated user
**Dependencies**: Task CRUD API Routes, Database Connection
**Implementation Steps**:
1. Verify all database queries in task routes filter by user_id
2. Add validation that JWT user_id matches URL user_id
3. Test that users cannot access other users' tasks
4. Ensure proper 403 Forbidden responses when user_id mismatch occurs
**Expected Outcome**: Complete user isolation with no cross-user data access possible
**Priority**: High

### Task 9: Error Handling & HTTP Status Codes
**Description**: Implement proper error handling with appropriate HTTP status codes
**Dependencies**: Task CRUD API Routes
**Implementation Steps**:
1. Add proper HTTP status codes (200, 201, 400, 401, 403, 404)
2. Create consistent error response format with JSON messages
3. Implement validation error handling for request bodies
4. Add proper exception handling for database operations
**Expected Outcome**: All endpoints return proper HTTP status codes and JSON error responses
**Priority**: High

### Task 10: Frontend Integration Verification
**Description**: Test backend API with existing frontend to ensure compatibility
**Dependencies**: All previous tasks
**Implementation Steps**:
1. Start backend server and verify endpoints are accessible
2. Test API calls from frontend (manually or via integration tests)
3. Verify JWT authentication flow works with Better Auth
4. Confirm all endpoints return expected data formats
**Expected Outcome**: Backend fully integrates with existing frontend without modifications
**Priority**: High

### Task 11: Security Review
**Description**: Conduct security review to ensure all security requirements are met
**Dependencies**: All previous tasks
**Implementation Steps**:
1. Verify all endpoints require JWT authentication
2. Test that user isolation is properly enforced
3. Confirm JWT verification is properly implemented
4. Check that sensitive data is not exposed inappropriately
**Expected Outcome**: Security review passed with no vulnerabilities found
**Priority**: High

### Task 12: Final Readiness Check
**Description**: Final verification that all success criteria are met
**Dependencies**: All previous tasks
**Implementation Steps**:
1. Run all endpoints through comprehensive test suite
2. Verify backend runs without errors
3. Confirm all security requirements are satisfied
4. Validate that frontend integration works as expected
**Expected Outcome**: Production-ready backend meeting all success criteria
**Priority**: High
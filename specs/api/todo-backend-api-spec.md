# API Specification: Backend Todo API

**Feature**: Backend Implementation for Phase II Todo Full-Stack Web Application
**Created**: 2026-01-09
**Spec Version**: 1.0

## Overview

This specification defines the REST API endpoints for the Phase II Todo Full-Stack Web Application. The API provides secure task management functionality with JWT-based authentication and user-level data isolation.

## Base URL

All endpoints are rooted at:
```
http://localhost:8000/api
```

## Authentication

All endpoints require JWT authentication via the Authorization header:
```
Authorization: Bearer <jwt_token>
```

The system will:
1. Extract the JWT token from the Authorization header
2. Verify the signature using BETTER_AUTH_SECRET
3. Decode the JWT payload to extract user_id
4. Compare the extracted user_id with the user_id in the URL path
5. Return 403 Forbidden if the user_ids don't match
6. Return 401 Unauthorized if token is missing or invalid

## Endpoints

### GET /{user_id}/tasks

Retrieve all tasks for a specific user.

#### Request
- Method: GET
- Headers:
  - Authorization: Bearer <valid_jwt_token>
- Path Parameters:
  - user_id (string): The ID of the user whose tasks to retrieve

#### Response
- Status: 200 OK
- Body: Array of task objects
```json
[
  {
    "id": 1,
    "user_id": "user123",
    "title": "Sample Task",
    "description": "Task description",
    "completed": false,
    "created_at": "2023-01-01T00:00:00Z",
    "updated_at": "2023-01-01T00:00:00Z"
  }
]
```

#### Error Responses
- 401 Unauthorized: Invalid or missing JWT token
- 403 Forbidden: JWT user_id does not match URL user_id
- 500 Internal Server Error: Server error

### POST /{user_id}/tasks

Create a new task for a specific user.

#### Request
- Method: POST
- Headers:
  - Authorization: Bearer <valid_jwt_token>
  - Content-Type: application/json
- Path Parameters:
  - user_id (string): The ID of the user creating the task
- Body:
```json
{
  "title": "Task Title",
  "description": "Task Description (optional)",
  "completed": false
}
```

#### Response
- Status: 201 Created
- Body: The created task object
```json
{
  "id": 1,
  "user_id": "user123",
  "title": "Task Title",
  "description": "Task Description",
  "completed": false,
  "created_at": "2023-01-01T00:00:00Z",
  "updated_at": "2023-01-01T00:00:00Z"
}
```

#### Error Responses
- 400 Bad Request: Invalid request body or validation errors
- 401 Unauthorized: Invalid or missing JWT token
- 403 Forbidden: JWT user_id does not match URL user_id
- 500 Internal Server Error: Server error

### GET /{user_id}/tasks/{id}

Retrieve a specific task for a user.

#### Request
- Method: GET
- Headers:
  - Authorization: Bearer <valid_jwt_token>
- Path Parameters:
  - user_id (string): The ID of the user
  - id (integer): The ID of the task to retrieve

#### Response
- Status: 200 OK
- Body: The task object
```json
{
  "id": 1,
  "user_id": "user123",
  "title": "Task Title",
  "description": "Task Description",
  "completed": false,
  "created_at": "2023-01-01T00:00:00Z",
  "updated_at": "2023-01-01T00:00:00Z"
}
```

#### Error Responses
- 401 Unauthorized: Invalid or missing JWT token
- 403 Forbidden: JWT user_id does not match URL user_id
- 404 Not Found: Task does not exist
- 500 Internal Server Error: Server error

### PUT /{user_id}/tasks/{id}

Update a specific task for a user.

#### Request
- Method: PUT
- Headers:
  - Authorization: Bearer <valid_jwt_token>
  - Content-Type: application/json
- Path Parameters:
  - user_id (string): The ID of the user
  - id (integer): The ID of the task to update
- Body:
```json
{
  "title": "Updated Task Title",
  "description": "Updated Task Description",
  "completed": true
}
```

#### Response
- Status: 200 OK
- Body: The updated task object
```json
{
  "id": 1,
  "user_id": "user123",
  "title": "Updated Task Title",
  "description": "Updated Task Description",
  "completed": true,
  "created_at": "2023-01-01T00:00:00Z",
  "updated_at": "2023-01-02T00:00:00Z"
}
```

#### Error Responses
- 400 Bad Request: Invalid request body or validation errors
- 401 Unauthorized: Invalid or missing JWT token
- 403 Forbidden: JWT user_id does not match URL user_id
- 404 Not Found: Task does not exist
- 500 Internal Server Error: Server error

### DELETE /{user_id}/tasks/{id}

Delete a specific task for a user.

#### Request
- Method: DELETE
- Headers:
  - Authorization: Bearer <valid_jwt_token>
- Path Parameters:
  - user_id (string): The ID of the user
  - id (integer): The ID of the task to delete

#### Response
- Status: 200 OK
- Body: Empty response body

#### Error Responses
- 401 Unauthorized: Invalid or missing JWT token
- 403 Forbidden: JWT user_id does not match URL user_id
- 404 Not Found: Task does not exist
- 500 Internal Server Error: Server error

### PATCH /{user_id}/tasks/{id}/complete

Update the completion status of a specific task for a user.

#### Request
- Method: PATCH
- Headers:
  - Authorization: Bearer <valid_jwt_token>
  - Content-Type: application/json
- Path Parameters:
  - user_id (string): The ID of the user
  - id (integer): The ID of the task to update
- Body:
```json
{
  "completed": true
}
```

#### Response
- Status: 200 OK
- Body: The updated task object
```json
{
  "id": 1,
  "user_id": "user123",
  "title": "Task Title",
  "description": "Task Description",
  "completed": true,
  "created_at": "2023-01-01T00:00:00Z",
  "updated_at": "2023-01-02T00:00:00Z"
}
```

#### Error Responses
- 400 Bad Request: Invalid request body
- 401 Unauthorized: Invalid or missing JWT token
- 403 Forbidden: JWT user_id does not match URL user_id
- 404 Not Found: Task does not exist
- 500 Internal Server Error: Server error

## Data Models

### Task
- id: integer (primary key, auto-generated)
- user_id: string (indexed, required)
- title: string (1-200 characters, required)
- description: string (optional, nullable)
- completed: boolean (default: false)
- created_at: datetime (auto-generated)
- updated_at: datetime (auto-generated, updated on change)

## Error Format

All error responses follow this format:
```json
{
  "detail": "Error message explaining what went wrong"
}
```

## Module Specifications

### Main Module (main.py)
- **Purpose**: Entry point for the FastAPI application
- **Responsibilities**: Initialize the application, register routes, configure middleware
- **Public Functions**: FastAPI app instance
- **Security Rules**: None (delegates to auth middleware)
- **Database Operations**: None
- **Error Handling**: Global exception handlers
- **Frontend Integration Notes**: Provides API entry point at /api
- **Acceptance Criteria**: App starts successfully and serves API endpoints

### Database Module (db.py)
- **Purpose**: Handle database connections and session management
- **Responsibilities**: Create database engine, manage sessions, handle connection pooling
- **Public Functions**: get_session(), create_db_and_tables()
- **Security Rules**: None
- **Database Operations**: Initialize database schema
- **Error Handling**: Connection error handling
- **Frontend Integration Notes**: Provides database connectivity for API
- **Acceptance Criteria**: Database connection established and sessions available

### Models Module (models.py)
- **Purpose**: Define database models using SQLModel
- **Responsibilities**: Define Task model with proper relationships and constraints
- **Public Functions**: Task model class
- **Security Rules**: None (data layer)
- **Database Operations**: Defines table structure
- **Error Handling**: Validation error handling
- **Frontend Integration Notes**: Defines data structure for tasks
- **Acceptance Criteria**: Task model matches required schema

### Auth Module (auth.py)
- **Purpose**: Handle JWT authentication and verification
- **Responsibilities**: Extract and verify JWT tokens, extract user_id
- **Public Functions**: verify_token(), get_current_user()
- **Security Rules**: Verify JWT signature, extract user_id, compare with URL
- **Database Operations**: None
- **Error Handling**: 401 for invalid tokens, 403 for user_id mismatch
- **Frontend Integration Notes**: Authenticates requests from frontend
- **Acceptance Criteria**: Correctly validates JWT tokens and enforces user isolation

### Dependencies Module (dependencies.py)
- **Purpose**: Define reusable dependency functions
- **Responsibilities**: Provide dependency injection for common operations
- **Public Functions**: get_current_active_user()
- **Security Rules**: Enforce authentication
- **Database Operations**: None
- **Error Handling**: Propagate auth errors
- **Frontend Integration Notes**: Provides authentication layer for endpoints
- **Acceptance Criteria**: Dependencies properly inject auth context

### Routes Module (routes/tasks.py)
- **Purpose**: Define task-related API endpoints
- **Responsibilities**: Implement all task CRUD operations
- **Public Functions**: All API endpoints for task management
- **Security Rules**: All endpoints require authentication
- **Database Operations**: All CRUD operations on Task table
- **Error Handling**: Proper HTTP status codes and error messages
- **Frontend Integration Notes**: Provides REST API for frontend to consume
- **Acceptance Criteria**: All endpoints function as specified

### Schemas Module (schemas/task.py)
- **Purpose**: Define request/response data schemas
- **Responsibilities**: Define Pydantic models for API validation
- **Public Functions**: TaskRead, TaskCreate, TaskUpdate schemas
- **Security Rules**: None (validation layer)
- **Database Operations**: None
- **Error Handling**: Validation error handling
- **Frontend Integration Notes**: Defines data contracts for API
- **Acceptance Criteria**: Schemas properly validate request/response data
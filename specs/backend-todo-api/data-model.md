# Data Model: Backend Implementation for Phase II Todo Full-Stack Web Application

**Feature**: Backend Implementation for Phase II Todo Full-Stack Web Application
**Date**: 2026-01-09
**Related Plan**: [plan.md](./plan.md)

## Entity Definitions

### Task
**Fields**:
- id: integer (primary key, auto-generated)
- user_id: string (indexed, required, links to authenticated user)
- title: string (1-200 characters, required)
- description: text (optional, nullable)
- completed: boolean (default: false)
- created_at: datetime (auto-generated on creation)
- updated_at: datetime (auto-generated on creation and updates)

**Validation Rules**:
- title must be between 1-200 characters
- user_id must match the authenticated user's ID from JWT token
- user_id must match the user_id in the URL parameter
- completed defaults to false if not specified

**Relationships**:
- Belongs to a user (identified by user_id from JWT)
- All operations must be filtered by user_id for security

**State Transitions**:
- created: When a new task is POSTed to /api/{user_id}/tasks
- updated: When a task is PUT to /api/{user_id}/tasks/{id} or PATCHed via /api/{user_id}/tasks/{id}/complete
- deleted: When a DELETE request is made to /api/{user_id}/tasks/{id}

## Database Schema

### Task Table
```sql
CREATE TABLE tasks (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR(255) NOT NULL,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    completed BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_tasks_user_id ON tasks(user_id);
CREATE INDEX idx_tasks_completed ON tasks(completed);
```

## API Contract Requirements

### Request Models
- TaskCreate: Requires title (1-200 chars), optional description, completed defaults to false
- TaskUpdate: Optional title, description, and completed fields

### Response Models
- Task: All fields including id, user_id, title, description, completed, created_at, updated_at
- TaskList: Array of Task objects

## Security Considerations

All database queries must include WHERE clause filtering by user_id to ensure multi-user isolation as required by the constitution.
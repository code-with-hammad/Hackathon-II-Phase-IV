# Database Specification: Todo Application

**Feature**: Backend Implementation for Phase II Todo Full-Stack Web Application
**Created**: 2026-01-09
**Spec Version**: 1.0

## Overview

This specification defines the database schema for the Phase II Todo Full-Stack Web Application. The database uses PostgreSQL with Neon Serverless and is accessed through SQLModel ORM.

## Database Configuration

- **Database Type**: PostgreSQL (Neon Serverless)
- **Connection URL**: Provided via DATABASE_URL environment variable
- **ORM**: SQLModel
- **Connection Pooling**: Managed by SQLModel/SQLAlchemy

## Schema Definition

### Task Table

The Task table stores user-specific tasks with the following structure:

#### Columns

- **id** (INTEGER, PRIMARY KEY, AUTO_INCREMENT)
  - Purpose: Unique identifier for each task
  - Constraints: Primary key, auto-generated
  - Index: Automatically indexed as primary key

- **user_id** (STRING, NOT NULL)
  - Purpose: Links the task to a specific user
  - Constraints: Cannot be null
  - Index: Indexed for efficient user-based queries
  - Format: String identifier matching the user's ID from JWT

- **title** (STRING, NOT NULL, MAX 200 CHARACTERS)
  - Purpose: The title of the task
  - Constraints: Cannot be null, length between 1-200 characters
  - Validation: Must be 1-200 characters

- **description** (TEXT, OPTIONAL)
  - Purpose: Optional detailed description of the task
  - Constraints: Nullable, no character limit

- **completed** (BOOLEAN, DEFAULT FALSE)
  - Purpose: Tracks whether the task is completed
  - Constraints: Boolean value, defaults to false

- **created_at** (DATETIME, NOT NULL)
  - Purpose: Timestamp when the task was created
  - Constraints: Auto-populated on record creation

- **updated_at** (DATETIME, NOT NULL)
  - Purpose: Timestamp when the task was last updated
  - Constraints: Auto-populated on record creation and updates

#### Indexes

- **user_id_index**: Index on user_id column for efficient retrieval of tasks by user
- **completed_index**: Index on completed column for efficient filtering by completion status
- **Primary Key**: Auto-created index on id column

#### Relationships

- The Task table is logically linked to users via the user_id field
- No foreign key constraint is explicitly defined (user records managed externally by auth system)

## Security Considerations

- All data access must be filtered by user_id to ensure data isolation
- No direct access to tasks of other users should be allowed
- Authentication and authorization handled at the application layer

## Data Access Patterns

### Queries

1. **Get all tasks for a user**:
   - Filter: WHERE user_id = :user_id
   - Used by: GET /api/{user_id}/tasks

2. **Get specific task for a user**:
   - Filter: WHERE user_id = :user_id AND id = :task_id
   - Used by: GET /api/{user_id}/tasks/{id}

3. **Create new task**:
   - Insert: With provided user_id and task data
   - Used by: POST /api/{user_id}/tasks

4. **Update specific task**:
   - Filter: WHERE user_id = :user_id AND id = :task_id
   - Update: Specified fields
   - Used by: PUT /api/{user_id}/tasks/{id}

5. **Delete specific task**:
   - Filter: WHERE user_id = :user_id AND id = :task_id
   - Used by: DELETE /api/{user_id}/tasks/{id}

6. **Update task completion**:
   - Filter: WHERE user_id = :user_id AND id = :task_id
   - Update: completed field only
   - Used by: PATCH /api/{user_id}/tasks/{id}/complete

## Performance Considerations

- Indexes on user_id and completed columns for efficient querying
- Efficient filtering ensures users only retrieve their own tasks
- DateTime fields allow for time-based queries if needed

## Module Specifications

### Database Module (db.py)
- **Component Name**: Database Connection Manager
- **Purpose**: Establish and manage database connections
- **Responsibilities**: Create database engine, provide session management, handle connection pooling
- **Public Functions**:
  - get_session(): Provides database session dependency
  - create_db_and_tables(): Initializes database schema
- **Security Rules**: None (connection layer)
- **Database Operations**: Initialize database engine and create tables
- **Error Handling**: Handle connection errors and database initialization issues
- **Frontend Integration Notes**: Provides foundation for all data operations
- **Acceptance Criteria**: Successfully connects to Neon PostgreSQL and manages sessions

### Models Module (models.py)
- **Component Name**: Task Model
- **Purpose**: Define the Task entity structure
- **Responsibilities**: Define SQLModel schema for Task table, validation rules, and database mapping
- **Public Functions**: Task model class definition
- **Security Rules**: None (data structure layer)
- **Database Operations**: Defines table schema and relationships
- **Error Handling**: Handles model validation errors
- **Frontend Integration Notes**: Defines the structure of task data exchanged with frontend
- **Acceptance Criteria**: Task model correctly maps to database schema with all required fields and constraints

## Migration Strategy

- Initial schema creation handled by SQLModel's create_db_and_tables() function
- Future migrations would be handled through Alembic or similar migration tools
- Environment-specific configuration via DATABASE_URL

## Constraints and Validation

- Title length validation: 1-200 characters
- Required fields: id, user_id, title, completed, created_at, updated_at
- Default values: completed = false, created_at = now, updated_at = now
- User isolation enforced at application level by filtering all queries by user_id
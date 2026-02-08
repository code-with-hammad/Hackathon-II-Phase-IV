# Data Model: Kubernetes Deployment for Todo Chatbot

## Entity Definitions

### User
- **Fields**:
  - id: Integer (Primary Key)
  - email: String (Unique, Indexed)
  - hashed_password: String
  - created_at: DateTime
  - updated_at: DateTime
- **Relationships**: One-to-many with Task
- **Validation**: Email format validation, password strength requirements

### Task
- **Fields**:
  - id: Integer (Primary Key)
  - title: String
  - description: Text (Optional)
  - completed: Boolean (Default: False)
  - user_id: Integer (Foreign Key to User)
  - created_at: DateTime
  - updated_at: DateTime
- **Relationships**: Many-to-one with User
- **Validation**: Title required, length constraints

### ChatMessage
- **Fields**:
  - id: Integer (Primary Key)
  - user_id: Integer (Foreign Key to User)
  - message: Text
  - response: Text
  - timestamp: DateTime
- **Relationships**: Many-to-one with User
- **Validation**: Message required

## State Transitions

### Task State Transitions
- `active` → `completed`: When PATCH /api/{user_id}/tasks/{id}/complete is called with completed=true
- `completed` → `active`: When PATCH /api/{user_id}/tasks/{id}/complete is called with completed=false

## Relationships

### User ↔ Task
- One-to-many relationship
- User can have many tasks
- Task belongs to one user
- Cascade delete: When user is deleted, all their tasks are deleted

### User ↔ ChatMessage
- One-to-many relationship
- User can have many chat messages
- ChatMessage belongs to one user

## Validation Rules

### User Validation
- Email must be unique
- Email must match standard email format
- Password must meet minimum strength requirements

### Task Validation
- Title is required and must be between 1-255 characters
- Description is optional and limited to 1000 characters
- Completed status is boolean (true/false)

### ChatMessage Validation
- Message is required
- Both message and response are limited to 10000 characters
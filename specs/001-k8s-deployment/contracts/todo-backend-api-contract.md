# API Contracts: Todo Chatbot Backend

## Authentication API

### POST /auth/login
Authenticate user and return JWT token

#### Request
```json
{
  "email": "string",
  "password": "string"
}
```

#### Response (200 OK)
```json
{
  "access_token": "string",
  "token_type": "bearer"
}
```

#### Response (401 Unauthorized)
```json
{
  "detail": "Incorrect email or password"
}
```

### POST /auth/signup
Register new user

#### Request
```json
{
  "email": "string",
  "password": "string"
}
```

#### Response (200 OK)
```json
{
  "access_token": "string",
  "token_type": "bearer"
}
```

#### Response (400 Bad Request)
```json
{
  "detail": "User already exists"
}
```

## Task API

### GET /api/{user_id}/tasks
Get all tasks for a user

#### Path Parameters
- user_id: integer

#### Headers
- Authorization: Bearer {token}

#### Response (200 OK)
```json
[
  {
    "id": 1,
    "title": "string",
    "description": "string",
    "completed": false,
    "user_id": 1,
    "created_at": "2023-01-01T00:00:00",
    "updated_at": "2023-01-01T00:00:00"
  }
]
```

### POST /api/{user_id}/tasks
Create a new task

#### Path Parameters
- user_id: integer

#### Headers
- Authorization: Bearer {token}

#### Request
```json
{
  "title": "string",
  "description": "string"
}
```

#### Response (201 Created)
```json
{
  "id": 1,
  "title": "string",
  "description": "string",
  "completed": false,
  "user_id": 1,
  "created_at": "2023-01-01T00:00:00",
  "updated_at": "2023-01-01T00:00:00"
}
```

### PUT /api/{user_id}/tasks/{id}
Update a task

#### Path Parameters
- user_id: integer
- id: integer

#### Headers
- Authorization: Bearer {token}

#### Request
```json
{
  "title": "string",
  "description": "string"
}
```

#### Response (200 OK)
```json
{
  "id": 1,
  "title": "string",
  "description": "string",
  "completed": false,
  "user_id": 1,
  "created_at": "2023-01-01T00:00:00",
  "updated_at": "2023-01-01T00:00:00"
}
```

### DELETE /api/{user_id}/tasks/{id}
Delete a task

#### Path Parameters
- user_id: integer
- id: integer

#### Headers
- Authorization: Bearer {token}

#### Response (204 No Content)

### PATCH /api/{user_id}/tasks/{id}/complete
Toggle task completion status

#### Path Parameters
- user_id: integer
- id: integer

#### Headers
- Authorization: Bearer {token}

#### Request
```json
{
  "completed": true
}
```

#### Response (200 OK)
```json
{
  "id": 1,
  "title": "string",
  "description": "string",
  "completed": true,
  "user_id": 1,
  "created_at": "2023-01-01T00:00:00",
  "updated_at": "2023-01-01T00:00:00"
}
```

## Chat API

### POST /api/{user_id}/chat
Send a message to the AI chatbot

#### Path Parameters
- user_id: integer

#### Headers
- Authorization: Bearer {token}

#### Request
```json
{
  "message": "string"
}
```

#### Response (200 OK)
```json
{
  "response": "string"
}
```

## Health Check API

### GET /health
Check the health status of the API

#### Response (200 OK)
```json
{
  "status": "healthy"
}
```
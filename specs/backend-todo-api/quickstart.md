# Quickstart Guide: Backend Implementation for Phase II Todo Full-Stack Web Application

**Feature**: Backend Implementation for Phase II Todo Full-Stack Web Application
**Date**: 2026-01-09

## Setup Instructions

### Prerequisites
- Python 3.11+
- pip package manager
- Access to Neon PostgreSQL database
- Better Auth configured for frontend

### Environment Variables
Create a `.env` file with the following variables:
```
DATABASE_URL=postgresql://neondb_owner:npg_gLmc08oIVnfb@ep-withered-rice-a76zh84t-pooler.ap-southeast-2.aws.neon.tech/neondb?sslmode=require&channel_binding=require
BETTER_AUTH_SECRET=Kf9TRhkuFA1rOsM67u5fH8Wuy0LypejY
BETTER_AUTH_URL=http://localhost:3000
```

### Installation
1. Navigate to the backend directory: `cd backend`
2. Install dependencies: `pip install -r requirements.txt`
3. Set up environment variables as shown above

### Running the Application
1. Start the server: `uvicorn main:app --reload --port 8000`
2. The API will be available at `http://localhost:8000`
3. API documentation available at `http://localhost:8000/docs`

## API Usage

### Authentication
All endpoints require a JWT token from Better Auth in the Authorization header:
```
Authorization: Bearer <jwt_token>
```

### Available Endpoints
- `GET /api/{user_id}/tasks` - Get all tasks for a user
- `POST /api/{user_id}/tasks` - Create a new task
- `GET /api/{user_id}/tasks/{id}` - Get a specific task
- `PUT /api/{user_id}/tasks/{id}` - Update a task
- `DELETE /api/{user_id}/tasks/{id}` - Delete a task
- `PATCH /api/{user_id}/tasks/{id}/complete` - Update task completion status

## Testing
Run tests with: `pytest`

## Troubleshooting
- If you get database connection errors, verify your DATABASE_URL is correct
- If authentication fails, ensure the BETTER_AUTH_SECRET matches the frontend configuration
- Check that the user_id in the URL matches the user_id in the JWT token
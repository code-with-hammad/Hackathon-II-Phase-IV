import requests
import json

# Test script to verify tasks API is working properly with authentication
BASE_URL = "http://127.0.0.1:8000"

print("Testing tasks API endpoints...")

# First, let's try to register a test user
print("\n1. Testing auth endpoints...")

try:
    # Signup a test user
    signup_response = requests.post(f"{BASE_URL}/auth/signup", json={
        "email": "test@example.com",
        "password": "testpassword123"
    })
    print(f"Signup response: {signup_response.status_code}")

    if signup_response.status_code == 200:
        auth_data = signup_response.json()
        token = auth_data.get("access_token")
        user_id = auth_data.get("user", {}).get("id")

        print(f"Token: {token[:20]}..." if token else "No token")
        print(f"User ID: {user_id}")

        if token:
            # Now test the tasks API with authentication
            print(f"\n2. Testing tasks API for user {user_id}...")

            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            }

            # Get tasks for the user
            tasks_response = requests.get(f"{BASE_URL}/api/{user_id}/tasks", headers=headers)
            print(f"Get tasks response: {tasks_response.status_code}")
            if tasks_response.status_code == 200:
                tasks = tasks_response.json()
                print(f"Tasks retrieved: {len(tasks)} tasks")
                for task in tasks:
                    print(f"  - {task.get('title', 'No title')} (ID: {task.get('id')})")
            else:
                print(f"Error getting tasks: {tasks_response.text}")

            # Create a new task
            print(f"\n3. Creating a new task...")
            new_task_response = requests.post(
                f"{BASE_URL}/api/{user_id}/tasks",
                json={
                    "title": "Test task from API test",
                    "description": "This is a test task created via the API"
                },
                headers=headers
            )
            print(f"Create task response: {new_task_response.status_code}")
            if new_task_response.status_code == 201:
                new_task = new_task_response.json()
                print(f"New task created with ID: {new_task.get('id')}")

                # Now get tasks again to see if the new task appears
                tasks_response = requests.get(f"{BASE_URL}/api/{user_id}/tasks", headers=headers)
                if tasks_response.status_code == 200:
                    tasks = tasks_response.json()
                    print(f"After creation, total tasks: {len(tasks)}")

            else:
                print(f"Error creating task: {new_task_response.text}")

    else:
        print(f"Signup failed: {signup_response.text}")

except requests.exceptions.ConnectionError:
    print("ERROR: Could not connect to backend server. Make sure it's running on http://127.0.0.1:8000")
except Exception as e:
    print(f"ERROR: {str(e)}")

print("\nTest completed!")
import requests
import json
import time

# Test script to verify tasks API is working properly with authentication
BASE_URL = "http://127.0.0.1:8000"

print("Testing tasks API endpoints with correct response format...")

# Create a new user with a unique email
unique_email = f"test_{int(time.time())}_final@example.com"
print(f"\n1. Creating new user with email: {unique_email}")

try:
    # Signup a new test user
    signup_response = requests.post(f"{BASE_URL}/auth/signup", json={
        "email": unique_email,
        "password": "testpassword123",
        "name": "Test User"
    })

    print(f"Signup response: {signup_response.status_code}")

    if signup_response.status_code == 200:
        auth_data = signup_response.json()
        print(f"Full signup response: {json.dumps(auth_data, indent=2)}")

        token = auth_data.get("token")
        user_id = auth_data.get("user_id")
        email = auth_data.get("email")

        print(f"Token: {token[:20]}..." if token else "No token")
        print(f"User ID: {user_id}")
        print(f"Email: {email}")

        if token and user_id:
            # Now test the tasks API with authentication
            print(f"\n2. Testing tasks API for user {user_id}...")

            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            }

            # Get tasks for the user (should be empty initially)
            tasks_response = requests.get(f"{BASE_URL}/api/{user_id}/tasks", headers=headers)
            print(f"Get tasks response: {tasks_response.status_code}")
            if tasks_response.status_code == 200:
                tasks = tasks_response.json()
                print(f"Initial tasks retrieved: {len(tasks)} tasks")
                for task in tasks:
                    print(f"  - {task.get('title', 'No title')} (ID: {task.get('id')}, Completed: {task.get('completed')})")

            # Create a new task
            print(f"\n3. Creating a new task...")
            new_task_response = requests.post(
                f"{BASE_URL}/api/{user_id}/tasks",
                json={
                    "title": "Final test task from API test",
                    "description": "This is a final test task created via the API"
                },
                headers=headers
            )
            print(f"Create task response: {new_task_response.status_code}")

            if new_task_response.status_code == 201:
                new_task = new_task_response.json()
                print(f"✓ SUCCESS: New task created with ID: {new_task.get('id')}")
                print(f"✓ New task title: {new_task.get('title')}")

                # Now get tasks again to see if the new task appears
                tasks_response = requests.get(f"{BASE_URL}/api/{user_id}/tasks", headers=headers)
                if tasks_response.status_code == 200:
                    tasks = tasks_response.json()
                    print(f"After creation, total tasks: {len(tasks)}")
                    for task in tasks:
                        print(f"  - {task.get('title', 'No title')} (ID: {task.get('id')}, Completed: {task.get('completed')})")

            elif new_task_response.status_code == 500:
                print(f"✗ 500 ERROR creating task: {new_task_response.text}")
                if new_task_response.headers.get('content-type', '').startswith('application/json'):
                    print(f"Full error response: {new_task_response.json()}")
                else:
                    print(f"Raw error response: {new_task_response.text}")
            else:
                print(f"✗ Other error creating task: {new_task_response.status_code}")
                print(f"Full error response: {new_task_response.text}")

    elif signup_response.status_code == 409:
        print("User already exists with this email, trying login instead...")

        # Try logging in with the unique email
        login_response = requests.post(f"{BASE_URL}/auth/login", json={
            "email": unique_email,
            "password": "testpassword123"
        })

        print(f"Login response: {login_response.status_code}")
        if login_response.status_code == 200:
            login_data = login_response.json()
            print(f"Full login response: {json.dumps(login_data, indent=2)}")

            token = login_data.get("token")
            user_id = login_data.get("user_id")

            print(f"Login successful - Token: {token[:20]}..." if token else "No token")
            print(f"User ID: {user_id}")

            if token and user_id:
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
                        print(f"  - {task.get('title', 'No title')} (ID: {task.get('id')}, Completed: {task.get('completed')})")
                else:
                    print(f"Error getting tasks: {tasks_response.text}")
                    if tasks_response.headers.get('content-type', '').startswith('application/json'):
                        print(f"Error details: {tasks_response.json()}")
        else:
            print(f"Login failed: {login_response.text}")
            if login_response.headers.get('content-type', '').startswith('application/json'):
                print(f"Error details: {login_response.json()}")

    else:
        print(f"Signup failed: {signup_response.text}")
        if signup_response.headers.get('content-type', '').startswith('application/json'):
            print(f"Error details: {signup_response.json()}")

except requests.exceptions.ConnectionError:
    print("ERROR: Could not connect to backend server. Make sure it's running on http://127.0.0.1:8000")
except Exception as e:
    print(f"ERROR: {str(e)}")

print("\nTest completed!")
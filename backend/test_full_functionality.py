"""
Full functionality test for the Todo backend
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import requests
import json
from datetime import datetime, timedelta
from jose import JWTError, jwt
import os

# Test constants
BASE_URL = "http://localhost:8000"
SECRET_KEY = os.getenv("BETTER_AUTH_SECRET", "Kf9TRhkuFA1rOsM67u5fH8Wuy0LypejY")

def test_auth_endpoints():
    """Test the authentication endpoints"""
    print("Testing Authentication Endpoints...")

    # Test signup
    print("\n1. Testing Signup...")
    signup_response = requests.post(f"{BASE_URL}/auth/signup", json={
        "email": "testuser@example.com",
        "password": "password123",
        "name": "Test User"
    })

    if signup_response.status_code == 200:
        print("✓ Signup endpoint working")
        signup_data = signup_response.json()
        token = signup_data.get('token')
        user_id = signup_data.get('user_id')
        print(f"✓ Got token: {token[:20]}..." if token else "✗ No token received")
    else:
        print(f"✗ Signup failed with status: {signup_response.status_code}")
        print(f"✗ Response: {signup_response.text}")
        return False

    # Test login with the same user
    print("\n2. Testing Login...")
    login_response = requests.post(f"{BASE_URL}/auth/login", json={
        "email": "testuser@example.com",
        "password": "password123"
    })

    if login_response.status_code == 200:
        print("✓ Login endpoint working")
        login_data = login_response.json()
        token = login_data.get('token')
        user_id = login_data.get('user_id')
        print(f"✓ Got token: {token[:20]}..." if token else "✗ No token received")
    else:
        print(f"✗ Login failed with status: {login_response.status_code}")
        print(f"✗ Response: {login_response.text}")
        return False

    return True

def test_task_endpoints():
    """Test the task endpoints using a JWT token"""
    print("\n\nTesting Task Endpoints...")

    # First, get a token by signing up
    signup_response = requests.post(f"{BASE_URL}/auth/signup", json={
        "email": "tasktest@example.com",
        "password": "password123",
        "name": "Task Test User"
    })

    if signup_response.status_code != 200:
        print("✗ Failed to get token for task testing")
        return False

    token_data = signup_response.json()
    token = token_data['token']
    user_id = token_data['user_id']

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    # Test creating a task
    print("\n3. Testing Create Task...")
    create_response = requests.post(f"{BASE_URL}/api/{user_id}/tasks",
                                   json={"title": "Test Task", "description": "Test Description"},
                                   headers=headers)

    if create_response.status_code == 201 or create_response.status_code == 200:
        print("✓ Create Task endpoint working")
        task_data = create_response.json()
        task_id = task_data.get('id')
        print(f"✓ Created task with ID: {task_id}")
    else:
        print(f"✗ Create Task failed with status: {create_response.status_code}")
        print(f"✗ Response: {create_response.text}")
        return False

    # Test getting tasks
    print("\n4. Testing Get Tasks...")
    get_response = requests.get(f"{BASE_URL}/api/{user_id}/tasks", headers=headers)

    if get_response.status_code == 200:
        print("✓ Get Tasks endpoint working")
        tasks = get_response.json()
        print(f"✓ Retrieved {len(tasks)} tasks")
    else:
        print(f"✗ Get Tasks failed with status: {get_response.status_code}")
        print(f"✗ Response: {get_response.text}")
        return False

    # Test updating a task (if we created one)
    if task_id:
        print("\n5. Testing Update Task...")
        update_response = requests.put(f"{BASE_URL}/api/{user_id}/tasks/{task_id}",
                                      json={"title": "Updated Test Task", "description": "Updated Description"},
                                      headers=headers)

        if update_response.status_code == 200:
            print("✓ Update Task endpoint working")
        else:
            print(f"✗ Update Task failed with status: {update_response.status_code}")
            print(f"✗ Response: {update_response.text}")
            return False

    # Test toggling completion status
    if task_id:
        print("\n6. Testing Toggle Task Completion...")
        patch_response = requests.patch(f"{BASE_URL}/api/{user_id}/tasks/{task_id}/complete",
                                       json={"completed": True},
                                       headers=headers)

        if patch_response.status_code == 200:
            print("✓ Toggle Task Completion endpoint working")
        else:
            print(f"✗ Toggle Task Completion failed with status: {patch_response.status_code}")
            print(f"✗ Response: {patch_response.text}")
            return False

    # Test deleting a task
    if task_id:
        print("\n7. Testing Delete Task...")
        delete_response = requests.delete(f"{BASE_URL}/api/{user_id}/tasks/{task_id}", headers=headers)

        if delete_response.status_code == 200:
            print("✓ Delete Task endpoint working")
        else:
            print(f"✗ Delete Task failed with status: {delete_response.status_code}")
            print(f"✗ Response: {delete_response.text}")
            return False

    return True

def run_tests():
    """Run all functionality tests"""
    print("=" * 60)
    print("TODO APP BACKEND FUNCTIONALITY TEST")
    print("=" * 60)

    print("\nChecking if backend is running at:", BASE_URL)

    try:
        health_response = requests.get(f"{BASE_URL}/health")
        if health_response.status_code == 200:
            print("✓ Backend is running")
        else:
            print("✗ Backend is not responding correctly")
            return False
    except requests.exceptions.ConnectionError:
        print("✗ Backend is not running. Please start it with: uvicorn main:app --reload --port 8000")
        return False

    # Run auth tests
    auth_success = test_auth_endpoints()

    # Run task tests
    task_success = test_task_endpoints()

    print("\n" + "=" * 60)
    print("TEST RESULTS:")
    print(f"Authentication endpoints: {'✓ PASS' if auth_success else '✗ FAIL'}")
    print(f"Task endpoints: {'✓ PASS' if task_success else '✗ FAIL'}")

    overall_success = auth_success and task_success
    print(f"Overall functionality: {'✓ PASS' if overall_success else '✗ FAIL'}")
    print("=" * 60)

    return overall_success

if __name__ == "__main__":
    run_tests()
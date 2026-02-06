import requests
import json
import uuid

BASE_URL = "http://127.0.0.1:8000"

def debug_auth():
    print("Debugging authentication flow...")

    # Generate unique email for test
    test_email = f"debuguser_{uuid.uuid4()}@example.com"
    test_password = "testpassword123"
    test_name = "Debug User"

    print(f"1. Signing up with email: {test_email}")
    try:
        signup_response = requests.post(f"{BASE_URL}/auth/signup", json={
            "email": test_email,
            "password": test_password,
            "name": test_name
        })
        print(f"Signup status: {signup_response.status_code}")
        if signup_response.status_code == 200:
            signup_data = signup_response.json()
            user_id = signup_data['user_id']
            print(f"Signup successful! User ID: {user_id} (type: {type(user_id)})")
        else:
            print(f"Signup failed: {signup_response.text}")
            return False
    except Exception as e:
        print(f"Signup error: {str(e)}")
        return False

    print(f"\n2. Logging in with email: {test_email}")
    try:
        login_response = requests.post(f"{BASE_URL}/auth/login", json={
            "email": test_email,
            "password": test_password
        })
        print(f"Login status: {login_response.status_code}")
        if login_response.status_code == 200:
            login_data = login_response.json()
            token = login_data['token']
            print(f"Login successful! Token received (length: {len(token)})")
        else:
            print(f"Login failed: {login_response.text}")
            return False
    except Exception as e:
        print(f"Login error: {str(e)}")
        return False

    print(f"\n3. Testing tasks endpoint: /api/{user_id}/tasks")
    try:
        headers = {"Authorization": f"Bearer {token}"}
        print(f"Making request with user_id: '{user_id}' (type: {type(user_id)})")
        print(f"Headers: {headers}")

        tasks_response = requests.get(f"{BASE_URL}/api/{user_id}/tasks", headers=headers)
        print(f"Tasks endpoint status: {tasks_response.status_code}")
        print(f"Response: {tasks_response.text}")

        if tasks_response.status_code == 200:
            print("SUCCESS: Tasks endpoint accessible!")
        else:
            print(f"FAILED: Tasks endpoint returned error")
    except Exception as e:
        print(f"Tasks endpoint error: {str(e)}")

    print("\nDebugging completed.")
    return True

if __name__ == "__main__":
    debug_auth()
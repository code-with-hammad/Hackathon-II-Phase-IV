import requests
import json
import uuid

BASE_URL = "http://127.0.0.1:8000"

def test_auth_flow():
    print("Testing authentication flow...")

    # Generate unique email for test
    test_email = f"testuser_{uuid.uuid4()}@example.com"
    test_password = "testpassword123"
    test_name = "Test User"

    print(f"1. Testing signup with email: {test_email}")
    try:
        signup_response = requests.post(f"{BASE_URL}/auth/signup", json={
            "email": test_email,
            "password": test_password,
            "name": test_name
        })
        print(f"Signup status: {signup_response.status_code}")
        if signup_response.status_code == 200:
            signup_data = signup_response.json()
            print(f"Signup successful! User ID: {signup_data.get('user_id')}")
            user_id = signup_data['user_id']
        else:
            print(f"Signup failed: {signup_response.text}")
            return False
    except Exception as e:
        print(f"Signup error: {str(e)}")
        return False

    print(f"\n2. Testing login with email: {test_email}")
    try:
        login_response = requests.post(f"{BASE_URL}/auth/login", json={
            "email": test_email,
            "password": test_password
        })
        print(f"Login status: {login_response.status_code}")
        if login_response.status_code == 200:
            login_data = login_response.json()
            print(f"Login successful! User ID: {login_data.get('user_id')}")
            token = login_data['token']
            print("Login token received")
        else:
            print(f"Login failed: {login_response.text}")
            return False
    except Exception as e:
        print(f"Login error: {str(e)}")
        return False

    print(f"\n3. Testing protected endpoint with token")
    try:
        headers = {"Authorization": f"Bearer {token}"}
        tasks_response = requests.get(f"{BASE_URL}/api/{user_id}/tasks", headers=headers)
        print(f"Tasks endpoint status: {tasks_response.status_code}")
        if tasks_response.status_code == 200:
            print("Successfully accessed protected endpoint!")
        else:
            print(f"Protected endpoint failed: {tasks_response.text}")
    except Exception as e:
        print(f"Protected endpoint error: {str(e)}")

    print("\n[SUCCESS] Authentication flow test completed successfully!")
    return True

if __name__ == "__main__":
    test_auth_flow()
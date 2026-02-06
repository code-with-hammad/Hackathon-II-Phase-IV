import requests
import json
import uuid

BASE_URL = "http://127.0.0.1:8000"

def test_login_immediately_after_signup():
    print("Testing login immediately after signup...")

    # Generate unique email for test
    test_email = f"logintest_{uuid.uuid4()}@example.com"
    test_password = "testpassword123"
    test_name = "Login Test User"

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
            user_id = signup_data.get('user_id')
            print(f"Signup successful! User ID: {user_id} (type: {type(user_id).__name__})")

            # Immediately try to login with the same credentials
            print(f"2. Immediately logging in with the same credentials...")
            login_response = requests.post(f"{BASE_URL}/auth/login", json={
                "email": test_email,
                "password": test_password
            })

            print(f"Login status: {login_response.status_code}")

            if login_response.status_code == 200:
                login_data = login_response.json()
                token = login_data.get('token')
                print(f"Login successful! Token received (length: {len(token) if token else 0})")

                # Now try to access a protected endpoint immediately after login
                print(f"3. Accessing protected endpoint after login...")
                headers = {"Authorization": f"Bearer {token}"}
                tasks_response = requests.get(f"{BASE_URL}/api/{user_id}/tasks", headers=headers)

                print(f"Tasks endpoint status: {tasks_response.status_code}")
                if tasks_response.status_code == 200:
                    print("SUCCESS: Can access protected endpoint after login!")
                    return True
                else:
                    print(f"FAILED: Protected endpoint returned error: {tasks_response.text}")
                    return False
            else:
                print(f"Login failed: {login_response.text}")
                return False
        else:
            print(f"Signup failed: {signup_response.text}")
            return False

    except Exception as e:
        print(f"Error in login flow: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_login_immediately_after_signup()
    if success:
        print("\n[SUCCESS] Login flow test passed!")
    else:
        print("\n[FAILURE] Login flow test failed!")
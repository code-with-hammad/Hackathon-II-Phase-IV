import requests
import json

# Test the backend auth endpoints directly
base_url = "http://localhost:8000"

print("Testing backend endpoints...")

try:
    # Test if the server is running
    print("\n1. Testing server health...")
    response = requests.get(f"{base_url}/health")
    print(f"Health check: {response.status_code} - {response.json() if response.status_code == 200 else 'Error'}")

    # Test if auth endpoints exist
    print("\n2. Testing auth endpoints availability...")

    # Try to login with demo user
    print("Attempting login with demo user...")
    login_response = requests.post(f"{base_url}/auth/login",
                                  json={"email": "demo@example.com", "password": "password"})
    print(f"Login response: {login_response.status_code}")
    if login_response.status_code == 200:
        print(f"Login successful: {login_response.json()}")
    else:
        print(f"Login failed: {login_response.text}")

    # Try to signup a new user
    print("\nAttempting to signup a new user...")
    signup_response = requests.post(f"{base_url}/auth/signup",
                                   json={"email": "test@example.com", "password": "password", "name": "Test User"})
    print(f"Signup response: {signup_response.status_code}")
    if signup_response.status_code == 200:
        print(f"Signup successful: {signup_response.json()}")
    else:
        print(f"Signup failed: {signup_response.text}")

except requests.exceptions.ConnectionError:
    print("❌ Backend server is not running or not accessible at http://localhost:8000")
    print("Please make sure the backend server is running with: uvicorn main:app --host 127.0.0.1 --port 8000 --reload")
except Exception as e:
    print(f"❌ Error testing backend: {str(e)}")
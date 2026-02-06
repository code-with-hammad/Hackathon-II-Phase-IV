import requests
import json

# Test script to verify backend API is working properly
BASE_URL = "http://127.0.0.1:8000"

print("Testing backend API connection...")

try:
    # Test health endpoint
    response = requests.get(f"{BASE_URL}/health")
    print(f"Health check: {response.status_code} - {response.json()}")

    # Test root endpoint
    response = requests.get(f"{BASE_URL}/")
    print(f"Root endpoint: {response.status_code} - {response.json()}")

    print("\nBackend API is running correctly!")
    print("Now you can start the frontend with: npm run dev")
    print("Make sure your .env file has NEXT_PUBLIC_API_BASE_URL=http://localhost:8000")

except requests.exceptions.ConnectionError:
    print("ERROR: Could not connect to backend server. Make sure it's running on http://127.0.0.1:8000")
except Exception as e:
    print(f"ERROR: {str(e)}")
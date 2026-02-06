import requests
import json

# Test the backend health endpoint
try:
    response = requests.get('http://127.0.0.1:8000/health')
    print(f"Health check: {response.status_code} - {response.json()}")
except Exception as e:
    print(f"Health check failed: {e}")

# Test the root endpoint
try:
    response = requests.get('http://127.0.0.1:8000/')
    print(f"Root endpoint: {response.status_code} - {response.json() if response.status_code == 200 else response.text}")
except Exception as e:
    print(f"Root endpoint failed: {e}")
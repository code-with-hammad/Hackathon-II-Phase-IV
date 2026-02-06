import requests
import sys

def test_server():
    try:
        print("Testing server connection...")
        response = requests.get("http://127.0.0.1:8000/health")
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        print("Server is responding correctly!")
    except requests.exceptions.ConnectionError:
        print("ERROR: Cannot connect to the server. The server might not be accessible.")
        print("Make sure the server is running on port 8000.")
    except Exception as e:
        print(f"ERROR: {str(e)}")

if __name__ == "__main__":
    test_server()
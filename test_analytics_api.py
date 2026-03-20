"""Test script to check analytics API endpoints"""
import requests
import json

# First login
login_data = {
    "username": "test@example.com",  # Change to your email
    "password": "testpass123"  # Change to your password
}

try:
    # Login
    response = requests.post("http://localhost:8000/api/v1/auth/login", data=login_data)
    if response.status_code != 200:
        print(f"Login failed: {response.status_code}")
        print("Please update the email/password in this script")
        exit(1)
    
    token = response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # Test token usage endpoint
    print("\n=== Token Usage ===")
    response = requests.get("http://localhost:8000/api/v1/analytics/tokens/usage?days=30", headers=headers)
    print(f"Status: {response.status_code}")
    data = response.json()
    print(json.dumps(data, indent=2))
    
    # Test usage summary
    print("\n=== Usage Summary ===")
    response = requests.get("http://localhost:8000/api/v1/analytics/usage/summary?days=30", headers=headers)
    print(f"Status: {response.status_code}")
    data = response.json()
    print(json.dumps(data, indent=2))
    
    # Test daily usage
    print("\n=== Daily Usage ===")
    response = requests.get("http://localhost:8000/api/v1/analytics/dashboard/daily?days=30", headers=headers)
    print(f"Status: {response.status_code}")
    data = response.json()
    print(json.dumps(data, indent=2))
    
    # Test cost summary
    print("\n=== Cost Summary ===")
    response = requests.get("http://localhost:8000/api/v1/analytics/costs/summary?days=30", headers=headers)
    print(f"Status: {response.status_code}")
    data = response.json()
    print(json.dumps(data, indent=2))
    
except Exception as e:
    print(f"Error: {e}")
    print("Make sure the backend server is running on http://localhost:8000")

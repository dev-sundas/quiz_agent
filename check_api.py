"""Check what the analytics API is returning"""
import requests
import json

# Login with test user
login_data = {"username": "test@example.com", "password": "testpass123"}

print("Trying to login... (update credentials in script if needed)")
try:
    response = requests.post("http://localhost:8000/api/v1/auth/login", data=login_data)
    if response.status_code != 200:
        print(f"Login failed with test creds. Trying admin...")
        login_data = {"username": "admin@admin.com", "password": "adminpass"}
        response = requests.post("http://localhost:8000/api/v1/auth/login", data=login_data)
    
    token = response.json().get("access_token")
    if not token:
        print("❌ Could not get token. Please login via browser and check console for API responses")
        exit(1)
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Test each endpoint
    endpoints = [
        ("Token Usage", "/api/v1/analytics/tokens/usage?days=30"),
        ("Usage Summary", "/api/v1/analytics/usage/summary?days=30"),
        ("Daily Usage", "/api/v1/analytics/dashboard/daily?days=30"),
        ("Cost Summary", "/api/v1/analytics/costs/summary?days=30"),
        ("Admin Stats", "/api/v1/admin/stats"),
        ("Attempts by Day", "/api/v1/admin/analytics/attempts-by-day?days=7"),
        ("Scores by Day", "/api/v1/admin/analytics/scores-by-day?days=7"),
        ("User Activity", "/api/v1/admin/analytics/user-activity?days=7"),
    ]
    
    for name, endpoint in endpoints:
        print(f"\n{'='*60}")
        print(f"{name}: {endpoint}")
        print('='*60)
        try:
            response = requests.get(f"http://localhost:8000{endpoint}", headers=headers, timeout=5)
            print(f"Status: {response.status_code}")
            data = response.json()
            
            # Print relevant parts
            if isinstance(data, dict):
                if 'data' in data:
                    data = data['data']
                
                # Show key fields
                if 'total_tokens' in data:
                    print(f"  total_tokens: {data.get('total_tokens')}")
                if 'total_cost' in data:
                    print(f"  total_cost: {data.get('total_cost')}")
                if 'request_count' in data:
                    print(f"  request_count: {data.get('request_count')}")
                if 'by_operation' in data:
                    print(f"  by_operation: {data.get('by_operation')}")
                if 'by_model' in data:
                    print(f"  by_model: {data.get('by_model')}")
                    
                print(f"  Full data: {json.dumps(data, indent=2, default=str)[:500]}")
            elif isinstance(data, list):
                print(f"  List with {len(data)} items")
                for item in data[:3]:
                    print(f"    {item}")
                    
        except Exception as e:
            print(f"  ❌ Error: {e}")
    
except Exception as e:
    print(f"❌ Error: {e}")
    print("\nMake sure backend is running on http://localhost:8000")

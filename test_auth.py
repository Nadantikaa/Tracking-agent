import requests
import json

base_url = 'http://15.206.102.169:8080'

try:
    resp = requests.get(f'{base_url}/v3/api-docs', timeout=5)
    data = resp.json()
    
    # Look for authentication/login endpoints
    auth_endpoints = [p for p in data['paths'].keys() if 'auth' in p.lower() or 'login' in p.lower() or 'token' in p.lower()]
    print(f'Authentication endpoints:')
    for endpoint in sorted(auth_endpoints):
        print(f'  {endpoint}')
    
except Exception as e:
    print(f'Error: {e}')

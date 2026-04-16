import requests
import json

base_url = 'http://15.206.102.169:8080'

try:
    resp = requests.get(f'{base_url}/v3/api-docs', timeout=5)
    data = resp.json()
    
    # Search for chat or message endpoints
    chat_endpoints = [p for p in data['paths'].keys() if 'chat' in p.lower() or 'message' in p.lower()]
    print(f'Chat/Message endpoints: {chat_endpoints}')
    
    # Show security schemes
    if 'components' in data and 'securitySchemes' in data['components']:
        print(f'\nSecurity schemes:')
        for scheme, details in data['components']['securitySchemes'].items():
            print(f'  {scheme}: {json.dumps(details, indent=2)}')
    
    # Show all endpoints that might be relevant
    print(f'\nAll endpoints:')
    for path in sorted(data['paths'].keys())[:20]:
        print(f'  {path}')
    
except Exception as e:
    print(f'Error: {e}')

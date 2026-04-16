#!/usr/bin/env python3
"""
Test script to verify chat API is working
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"
CHAT_URL = f"{BASE_URL}/chat"

def test_chat_api():
    """Test the chat endpoint"""
    try:
        print("🧪 Testing Chat API...")
        print(f"📍 Testing endpoint: {CHAT_URL}")
        
        # Test with a simple message
        message = "What projects do we have?"
        payload = {"message": message}
        
        print(f"\n📤 Sending: {json.dumps(payload)}")
        
        response = requests.post(CHAT_URL, json=payload, timeout=30)
        
        print(f"📥 Status Code: {response.status_code}")
        print(f"📥 Response: {response.text}")
        
        if response.status_code == 200:
            try:
                data = response.json()
                print("\n✅ SUCCESS!")
                print(f"Reply: {data.get('reply', 'No reply field')}")
                return True
            except json.JSONDecodeError:
                print(f"⚠️  Response is not JSON: {response.text}")
                return False
        else:
            print(f"\n❌ Error: HTTP {response.status_code}")
            return False
            
    except requests.ConnectionError as e:
        print(f"❌ Connection Error: {e}")
        print("Make sure the backend server is running on port 8000")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_projects():
    """Test the projects endpoint"""
    try:
        print("\n\n🧪 Testing Projects API...")
        url = f"{BASE_URL}/projects"
        print(f"📍 Testing endpoint: {url}")
        
        response = requests.get(url, timeout=10)
        print(f"📥 Status Code: {response.status_code}")
        
        if response.status_code == 200:
            try:
                data = response.json()
                print(f"✅ Got {len(data)} projects")
                for pid, proj in list(data.items())[:2]:
                    print(f"  - {pid}: {proj.get('name', 'Unknown')}")
                return True
            except json.JSONDecodeError:
                print(f"❌ Response is not JSON")
                return False
        else:
            print(f"❌ Error: HTTP {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("CHAT API TEST SCRIPT")
    print("=" * 50)
    
    # Wait a moment for server to be ready
    print("\n⏳ Waiting for server to be ready...")
    time.sleep(2)
    
    # Test projects endpoint first (simpler)
    projects_ok = test_projects()
    
    # Then test chat
    chat_ok = test_chat_api()
    
    print("\n" + "=" * 50)
    print("TEST SUMMARY")
    print("=" * 50)
    print(f"Projects API: {'✅ PASS' if projects_ok else '❌ FAIL'}")
    print(f"Chat API: {'✅ PASS' if chat_ok else '❌ FAIL'}")
    print("=" * 50)

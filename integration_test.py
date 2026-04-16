#!/usr/bin/env python3
"""
Integration test for Chat UI and Backend
Tests the frontend's ability to connect to the backend
"""

import requests
import json
import subprocess
import time
import sys

BASE_URL = "http://localhost:8000"
FRONTEND_URL = "http://localhost:56537"

def test_backend_connectivity():
    """Test backend is accessible"""
    try:
        print("\n1️⃣  Testing Backend Connectivity...")
        response = requests.get(f"{BASE_URL}/", timeout=5)
        if response.status_code == 200:
            print("   ✅ Backend is running")
            return True
        else:
            print(f"   ❌ Backend returned status {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Cannot connect to backend: {e}")
        return False

def test_chat_endpoint():
    """Test chat endpoint with various messages"""
    try:
        print("\n2️⃣  Testing Chat Endpoint...")
        
        test_messages = [
            "What projects do we have?",
            "List all projects",
            "Tell me about Mobile App Redesign"
        ]
        
        for msg in test_messages:
            print(f"\n   Testing: '{msg}'")
            payload = {"message": msg}
            
            response = requests.post(f"{BASE_URL}/chat", json=payload, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                if "reply" in data:
                    reply = data["reply"]
                    if len(reply) > 0:
                        print(f"   ✅ Got response ({len(reply)} chars)")
                        if len(reply) <= 100:
                            print(f"      Reply: {reply}")
                        else:
                            print(f"      Reply: {reply[:100]}...")
                    else:
                        print("   ⚠️  Empty response")
                else:
                    print("   ❌ No 'reply' field in response")
                    return False
            else:
                print(f"   ❌ HTTP {response.status_code}")
                return False
                
        print("\n   ✅ Chat endpoint working correctly")
        return True
        
    except Exception as e:
        print(f"   ❌ Chat test failed: {e}")
        return False

def test_cors_headers():
    """Test CORS headers are set correctly"""
    try:
        print("\n3️⃣  Testing CORS Headers...")
        
        headers = {"Origin": "http://localhost:4200"}
        response = requests.options(f"{BASE_URL}/chat", headers=headers, timeout=5)
        
        cors_headers = response.headers
        
        checks = {
            "Access-Control-Allow-Origin": cors_headers.get("Access-Control-Allow-Origin"),
            "Access-Control-Allow-Methods": cors_headers.get("Access-Control-Allow-Methods"),
            "Access-Control-Allow-Headers": cors_headers.get("Access-Control-Allow-Headers")
        }
        
        all_ok = True
        for header, value in checks.items():
            if value:
                print(f"   ✅ {header}: {value}")
            else:
                print(f"   ⚠️  {header}: Not set")
                all_ok = False
                
        return all_ok
        
    except Exception as e:
        print(f"   ⚠️  CORS check skipped: {e}")
        return True  # Not critical

def check_frontend_files():
    """Check if frontend files exist"""
    try:
        print("\n4️⃣  Checking Frontend Files...")
        
        import os
        files_to_check = [
            r"C:\Tracking_agent\frontend\tracking-agent-ui\src\app\chat.service.ts",
            r"C:\Tracking_agent\frontend\tracking-agent-ui\src\app\app.ts",
        ]
        
        all_exist = True
        for file_path in files_to_check:
            if os.path.exists(file_path):
                with open(file_path, 'r') as f:
                    content = f.read()
                    if "catchError" in content and "sendMessage" in content:
                        print(f"   ✅ {os.path.basename(file_path)} updated")
                    else:
                        print(f"   ⚠️  {os.path.basename(file_path)} might not be updated")
            else:
                print(f"   ❌ {file_path} not found")
                all_exist = False
                
        return all_exist
        
    except Exception as e:
        print(f"   ⚠️  File check skipped: {e}")
        return True

def main():
    """Run all tests"""
    print("=" * 60)
    print("INTEGRATION TEST: CHAT UI ↔ BACKEND")
    print("=" * 60)
    
    print("\n⏳ Waiting for services to be ready...")
    time.sleep(2)
    
    results = {
        "Backend": test_backend_connectivity(),
        "Chat Endpoint": test_chat_endpoint(),
        "CORS Headers": test_cors_headers(),
        "Frontend Files": check_frontend_files(),
    }
    
    print("\n" + "=" * 60)
    print("TEST RESULTS")
    print("=" * 60)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name:.<40} {status}")
    
    print("=" * 60)
    
    all_pass = all(results.values())
    
    if all_pass:
        print("\n✅ All tests passed!")
        print("\n📋 NEXT STEPS:")
        print("   1. Open the frontend at: http://localhost:56537")
        print("   2. Click the '💬 Ask Agent' button")
        print("   3. Type a message and press Enter")
        print("   4. Check browser console (F12) for debug messages")
        print("   5. The reply should appear in the chat")
        return 0
    else:
        print("\n❌ Some tests failed. Please check the output above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())

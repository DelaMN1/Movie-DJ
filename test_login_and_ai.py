#!/usr/bin/env python3
"""
Test script to check login and AI recommendations access
"""

import requests
import json

def test_login_and_ai():
    """Test login and AI recommendations access"""
    
    base_url = "http://127.0.0.1:5000"
    session = requests.Session()
    
    print("🧪 Testing Login and AI Recommendations Access...")
    
    # First, let's test if the server is running
    try:
        response = session.get(f"{base_url}/")
        print(f"✅ Server is running (Status: {response.status_code})")
    except requests.exceptions.ConnectionError:
        print("❌ Server is not running. Please start the server with: python run.py")
        return
    
    # Test login page
    try:
        response = session.get(f"{base_url}/auth/login")
        print(f"✅ Login page (Status: {response.status_code})")
        
        if response.status_code == 200:
            print("   → Login page is accessible")
        else:
            print(f"   ❌ Unexpected status code: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error accessing login page: {e}")
    
    # Test AI recommendations page without login (should redirect to login)
    try:
        response = session.get(f"{base_url}/ai-recommendations/recommendations-page")
        print(f"✅ AI recommendations page without login (Status: {response.status_code})")
        
        if response.status_code == 302:
            print("   → Correctly redirecting to login (expected)")
        elif response.status_code == 200:
            print("   ⚠️  Page accessible without login (unexpected)")
        else:
            print(f"   ❌ Unexpected status code: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error accessing AI recommendations page: {e}")
    
    # Test generate recommendations endpoint without login (should redirect to login)
    try:
        response = session.post(f"{base_url}/ai-recommendations/generate-from-watched")
        print(f"✅ Generate recommendations without login (Status: {response.status_code})")
        
        if response.status_code == 302:
            print("   → Correctly redirecting to login (expected)")
        elif response.status_code == 200:
            print("   ⚠️  Endpoint accessible without login (unexpected)")
        else:
            print(f"   ❌ Unexpected status code: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error accessing generate recommendations endpoint: {e}")
    
    print("\n🎉 Login and AI Access Test Complete!")
    print("\n📝 Next Steps:")
    print("1. Open http://127.0.0.1:5000 in your browser")
    print("2. Click 'Login' or go to http://127.0.0.1:5000/auth/login")
    print("3. Log in with your credentials")
    print("4. After logging in, visit http://127.0.0.1:5000/ai-recommendations/recommendations-page")
    print("5. Click 'Generate AI Recommendations'")
    print("6. Check if recommendations appear")
    print("\n🔍 If still not working:")
    print("- Check browser's developer console for JavaScript errors")
    print("- Check server logs for backend errors")
    print("- Make sure you have watched movies in your account")

if __name__ == "__main__":
    test_login_and_ai() 
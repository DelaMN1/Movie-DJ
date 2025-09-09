#!/usr/bin/env python3
"""
Simple test to check Flask-Login authentication
"""

import requests
import json

def test_auth_simple():
    """Test basic Flask-Login authentication"""
    
    base_url = "http://127.0.0.1:5000"
    session = requests.Session()
    
    print("🧪 Testing Basic Flask-Login Authentication...")
    
    # Test home page (should be accessible without login)
    try:
        response = session.get(f"{base_url}/")
        print(f"✅ Home page (Status: {response.status_code})")
        
        if response.status_code == 200:
            print("   → Home page accessible (expected)")
        else:
            print(f"   ❌ Unexpected status code: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error accessing home page: {e}")
    
    # Test a protected route (should redirect to login)
    try:
        response = session.get(f"{base_url}/profile")
        print(f"✅ Profile page without login (Status: {response.status_code})")
        
        if response.status_code == 302:
            print("   → Correctly redirecting to login (expected)")
        elif response.status_code == 200:
            print("   ⚠️  Profile accessible without login (unexpected)")
        else:
            print(f"   ❌ Unexpected status code: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error accessing profile page: {e}")
    
    # Test login form submission
    try:
        login_data = {
            'username': 'demo',
            'password': 'demo123'
        }
        
        response = session.post(f"{base_url}/auth/login", data=login_data, allow_redirects=False)
        print(f"✅ Login attempt (Status: {response.status_code})")
        
        if response.status_code == 302:
            print("   → Login successful, redirecting (expected)")
            print(f"   📍 Redirect location: {response.headers.get('Location', 'Unknown')}")
        elif response.status_code == 200:
            print("   ⚠️  Login form returned (might be invalid credentials)")
        else:
            print(f"   ❌ Unexpected status code: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error during login: {e}")
    
    # Test profile page after login attempt
    try:
        response = session.get(f"{base_url}/profile")
        print(f"✅ Profile page after login (Status: {response.status_code})")
        
        if response.status_code == 200:
            print("   → Profile accessible after login (expected)")
        elif response.status_code == 302:
            print("   → Still redirecting to login (login might have failed)")
        else:
            print(f"   ❌ Unexpected status code: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error accessing profile after login: {e}")
    
    # Test AI recommendations page after login attempt
    try:
        response = session.get(f"{base_url}/ai-recommendations/recommendations-page")
        print(f"✅ AI recommendations after login (Status: {response.status_code})")
        
        if response.status_code == 200:
            print("   → AI recommendations accessible after login (expected)")
            content = response.text
            if "Generate AI Recommendations" in content:
                print("   ✅ 'Generate AI Recommendations' button found")
            else:
                print("   ❌ 'Generate AI Recommendations' button not found")
        elif response.status_code == 302:
            print("   → Still redirecting to login (login might have failed)")
        else:
            print(f"   ❌ Unexpected status code: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error accessing AI recommendations after login: {e}")
    
    print("\n🎉 Basic Authentication Test Complete!")
    print("\n📝 Analysis:")
    print("- If profile redirects to login: Authentication is working")
    print("- If AI recommendations are accessible without login: There's an issue")
    print("- If login doesn't work: Check credentials or server logs")

if __name__ == "__main__":
    test_auth_simple() 
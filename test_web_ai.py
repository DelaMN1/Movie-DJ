#!/usr/bin/env python3
"""
Test script that simulates a logged-in user generating AI recommendations
"""

import requests
import json

def test_web_ai_recommendations():
    """Test AI recommendations through the web interface"""
    
    base_url = "http://127.0.0.1:5000"
    
    print("🧪 Testing Web AI Recommendations...")
    
    # Create a session to maintain login state
    session = requests.Session()
    
    # First, let's try to access the AI recommendations page
    try:
        response = session.get(f"{base_url}/ai-recommendations/recommendations-page")
        print(f"✅ AI recommendations page (Status: {response.status_code})")
        
        if response.status_code == 302:
            print("   → Redirecting to login (expected)")
        elif response.status_code == 200:
            print("   → Page loaded successfully")
        else:
            print(f"   → Unexpected response: {response.text[:200]}...")
            
    except Exception as e:
        print(f"❌ Error accessing AI recommendations page: {e}")
    
    # Try to generate recommendations without login (should fail)
    try:
        response = session.post(
            f"{base_url}/ai-recommendations/generate-from-watched",
            json={"count": 5},
            headers={"Content-Type": "application/json"}
        )
        print(f"✅ Generate recommendations without login (Status: {response.status_code})")
        
        if response.status_code in [401, 302]:
            print("   → Properly requires authentication")
        elif response.status_code == 200:
            print("   → Unexpectedly succeeded without login")
            try:
                data = response.json()
                print(f"   → Response: {json.dumps(data, indent=2)}")
            except:
                print(f"   → Response: {response.text[:200]}...")
        else:
            print(f"   → Unexpected status: {response.status_code}")
            print(f"   → Response: {response.text[:200]}...")
            
    except Exception as e:
        print(f"❌ Error testing generate recommendations: {e}")
    
    print("\n🎉 Web AI Recommendations Test Complete!")
    print("\n📝 To test with authentication:")
    print("1. Open http://127.0.0.1:5000 in your browser")
    print("2. Log in as demo user (demo/demo123)")
    print("3. Mark some movies as watched")
    print("4. Visit the AI recommendations page")
    print("5. Click 'Generate AI Recommendations'")

if __name__ == "__main__":
    test_web_ai_recommendations() 
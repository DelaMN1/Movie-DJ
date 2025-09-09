#!/usr/bin/env python3
"""
Test script for AI recommendations endpoint
"""

import requests
import json

def test_ai_recommendations():
    """Test the AI recommendations endpoint"""
    
    # Base URL
    base_url = "http://127.0.0.1:5000"
    
    print("🧪 Testing AI Recommendations Endpoint...")
    
    # First, let's test if the server is running
    try:
        response = requests.get(f"{base_url}/")
        print(f"✅ Server is running (Status: {response.status_code})")
    except requests.exceptions.ConnectionError:
        print("❌ Server is not running. Please start the server with: python run.py")
        return
    
    # Test the AI recommendations page (should redirect to login)
    try:
        response = requests.get(f"{base_url}/ai-recommendations/recommendations-page")
        print(f"✅ AI recommendations page route exists (Status: {response.status_code})")
        if response.status_code == 302:
            print("   → Redirecting to login (expected)")
    except Exception as e:
        print(f"❌ Error accessing AI recommendations page: {e}")
    
    # Test the generate recommendations endpoint (should fail without login)
    try:
        response = requests.post(
            f"{base_url}/ai-recommendations/generate-from-watched",
            json={"count": 5},
            headers={"Content-Type": "application/json"}
        )
        print(f"✅ Generate recommendations endpoint exists (Status: {response.status_code})")
        if response.status_code == 401 or response.status_code == 302:
            print("   → Requires authentication (expected)")
        else:
            print(f"   → Response: {response.text[:200]}...")
    except Exception as e:
        print(f"❌ Error testing generate recommendations: {e}")
    
    print("\n🎉 AI Recommendations Endpoint Test Complete!")
    print("\n📝 To test the full functionality:")
    print("1. Open http://127.0.0.1:5000 in your browser")
    print("2. Log in as demo user (demo/demo123)")
    print("3. Mark some movies as watched")
    print("4. Visit the AI recommendations page")
    print("5. Click 'Generate AI Recommendations'")

if __name__ == "__main__":
    test_ai_recommendations() 
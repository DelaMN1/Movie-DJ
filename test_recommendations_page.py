#!/usr/bin/env python3
"""
Test the recommendations page functionality
"""

import os
import sys
import requests
import json
from datetime import datetime

# Add the app directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

def test_recommendations_page():
    """Test the recommendations page"""
    print("🧪 Testing Recommendations Page")
    print("=" * 50)
    
    # Test 1: Check if server is running
    print("\n1. Testing server connectivity...")
    try:
        response = requests.get("http://127.0.0.1:5000/status", timeout=5)
        if response.status_code == 200:
            print("✅ Server is running")
        else:
            print(f"❌ Server returned status code: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Cannot connect to server: {e}")
        return False
    
    # Test 2: Test recommendations page (should redirect to login if not authenticated)
    print("\n2. Testing recommendations page...")
    try:
        response = requests.get("http://127.0.0.1:5000/recommendations", timeout=10)
        print(f"   - Status code: {response.status_code}")
        print(f"   - Content length: {len(response.text)}")
        
        if response.status_code == 200:
            if "Sign In" in response.text:
                print("   ⚠️  Page requires authentication (redirected to login)")
            elif "recommendations" in response.text.lower():
                print("   ✅ Recommendations page loaded successfully")
            else:
                print("   ❓ Page loaded but content unclear")
        elif response.status_code == 302:
            print("   ⚠️  Redirected (likely to login)")
        else:
            print(f"   ❌ Unexpected status code: {response.status_code}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Recommendations page test error: {e}")
    
    # Test 3: Test AI recommendations page
    print("\n3. Testing AI recommendations page...")
    try:
        response = requests.get("http://127.0.0.1:5000/ai-recommendations/recommendations-page", timeout=10)
        print(f"   - Status code: {response.status_code}")
        print(f"   - Content length: {len(response.text)}")
        
        if response.status_code == 200:
            if "Sign In" in response.text:
                print("   ⚠️  Page requires authentication (redirected to login)")
            elif "ai-recommendations" in response.text.lower():
                print("   ✅ AI recommendations page loaded successfully")
            else:
                print("   ❓ Page loaded but content unclear")
        elif response.status_code == 302:
            print("   ⚠️  Redirected (likely to login)")
        else:
            print(f"   ❌ Unexpected status code: {response.status_code}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ AI recommendations page test error: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 Recommendations page test completed!")
    print("\nNext steps:")
    print("1. Make sure you're logged in to the application")
    print("2. Visit http://127.0.0.1:5000/recommendations")
    print("3. Check if recommendations are displayed")
    print("4. If not, try the AI recommendations page: http://127.0.0.1:5000/ai-recommendations/recommendations-page")

if __name__ == "__main__":
    test_recommendations_page() 
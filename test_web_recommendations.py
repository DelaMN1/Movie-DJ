#!/usr/bin/env python3
"""
Test script to check the web interface for AI recommendations
"""

import requests
import json

def test_web_recommendations():
    """Test the web interface for AI recommendations"""
    
    base_url = "http://127.0.0.1:5000"
    
    print("🧪 Testing Web AI Recommendations Interface...")
    
    # First, let's test if the server is running
    try:
        response = requests.get(f"{base_url}/")
        print(f"✅ Server is running (Status: {response.status_code})")
    except requests.exceptions.ConnectionError:
        print("❌ Server is not running. Please start the server with: python run.py")
        return
    
    # Test the AI recommendations page
    try:
        response = requests.get(f"{base_url}/ai-recommendations/recommendations-page")
        print(f"✅ AI recommendations page (Status: {response.status_code})")
        
        if response.status_code == 200:
            print("   → Page is accessible")
            
            # Check if the page contains the expected content
            content = response.text
            if "Generate AI Recommendations" in content:
                print("   ✅ 'Generate AI Recommendations' button found")
            else:
                print("   ❌ 'Generate AI Recommendations' button not found")
                
            if "Your AI Recommendations" in content:
                print("   ✅ 'Your AI Recommendations' section found")
            else:
                print("   ❌ 'Your AI Recommendations' section not found")
                
        elif response.status_code == 302:
            print("   → Redirecting to login (expected)")
        else:
            print(f"   ❌ Unexpected status code: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error accessing AI recommendations page: {e}")
    
    # Test the generate recommendations endpoint
    try:
        response = requests.post(f"{base_url}/ai-recommendations/generate-from-watched")
        print(f"✅ Generate recommendations endpoint (Status: {response.status_code})")
        
        if response.status_code == 200:
            print("   → Endpoint is accessible")
            
            # Try to parse the response
            try:
                data = response.json()
                print(f"   📝 Response type: {type(data)}")
                if isinstance(data, dict):
                    print(f"   📊 Success: {data.get('success', 'Unknown')}")
                    print(f"   📝 Message: {data.get('message', 'No message')}")
                    print(f"   🎬 Recommendations count: {len(data.get('recommendations', []))}")
                    
                    if data.get('recommendations'):
                        print("   ✅ Recommendations found!")
                        for i, rec in enumerate(data['recommendations'][:3], 1):
                            movie = rec.get('movie', {})
                            print(f"     {i}. {movie.get('title', 'Unknown')}")
                    else:
                        print("   ❌ No recommendations in response")
                        
            except json.JSONDecodeError:
                print("   📄 Response is not JSON (likely HTML)")
                if "Sign In" in response.text:
                    print("   🔐 Redirected to login page")
                else:
                    print("   📄 Response is HTML content")
                    
        elif response.status_code == 302:
            print("   → Redirecting to login (expected)")
        else:
            print(f"   ❌ Unexpected status code: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error accessing generate recommendations endpoint: {e}")
    
    # Test user stats endpoint
    try:
        response = requests.get(f"{base_url}/ai-recommendations/user-stats")
        print(f"✅ User stats endpoint (Status: {response.status_code})")
        
        if response.status_code == 200:
            try:
                data = response.json()
                print(f"   📊 Watched movies: {data.get('watched_count', 'Unknown')}")
                print(f"   📊 Recommendations: {data.get('recommendations_count', 'Unknown')}")
            except json.JSONDecodeError:
                print("   📄 Response is not JSON")
        elif response.status_code == 302:
            print("   → Redirecting to login (expected)")
        else:
            print(f"   ❌ Unexpected status code: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error accessing user stats endpoint: {e}")
    
    print("\n🎉 Web Interface Test Complete!")
    print("\n📝 Next Steps:")
    print("1. Open http://127.0.0.1:5000 in your browser")
    print("2. Log in with your credentials")
    print("3. Visit the AI recommendations page")
    print("4. Check the browser's developer console for any JavaScript errors")
    print("5. Check the server logs for any backend errors")

if __name__ == "__main__":
    test_web_recommendations() 
#!/usr/bin/env python3
"""
Test script for the Watched Movies feature.
This script tests the API endpoints and database functionality.
"""

import requests
import json
import sys
from pathlib import Path

# Configuration
BASE_URL = "http://127.0.0.1:5000"
TEST_MOVIE_ID = 550  # Fight Club (popular test movie)

def test_mark_watched():
    """Test marking a movie as watched."""
    print("🧪 Testing POST /mark_watched...")
    
    url = f"{BASE_URL}/mark_watched"
    data = {"movie_id": TEST_MOVIE_ID}
    
    try:
        response = requests.post(url, json=data)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        
        if response.status_code == 200:
            print("✅ Mark watched test passed!")
            return True
        else:
            print("❌ Mark watched test failed!")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Network error: {e}")
        return False

def test_unmark_watched():
    """Test removing a movie from watched list."""
    print("\n🧪 Testing DELETE /unmark_watched...")
    
    url = f"{BASE_URL}/unmark_watched"
    data = {"movie_id": TEST_MOVIE_ID}
    
    try:
        response = requests.delete(url, json=data)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        
        if response.status_code == 200:
            print("✅ Unmark watched test passed!")
            return True
        else:
            print("❌ Unmark watched test failed!")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Network error: {e}")
        return False

def test_watched_status():
    """Test checking watched status."""
    print("\n🧪 Testing GET /api/watched-status/<movie_id>...")
    
    url = f"{BASE_URL}/api/watched-status/{TEST_MOVIE_ID}"
    
    try:
        response = requests.get(url)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        
        if response.status_code == 200:
            print("✅ Watched status test passed!")
            return True
        else:
            print("❌ Watched status test failed!")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Network error: {e}")
        return False

def test_watched_movies_list():
    """Test getting user's watched movies list."""
    print("\n🧪 Testing GET /api/watched-movies...")
    
    url = f"{BASE_URL}/api/watched-movies"
    
    try:
        response = requests.get(url)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        
        if response.status_code == 200:
            print("✅ Watched movies list test passed!")
            return True
        else:
            print("❌ Watched movies list test failed!")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Network error: {e}")
        return False

def main():
    """Run all tests."""
    print("🎬 Testing Watched Movies Feature")
    print("=" * 40)
    
    # Check if server is running
    try:
        response = requests.get(f"{BASE_URL}/")
        if response.status_code != 200:
            print("❌ Server is not running or not accessible")
            print("Please start the Flask application first:")
            print("python app/main.py")
            return
    except requests.exceptions.RequestException:
        print("❌ Cannot connect to server")
        print("Please start the Flask application first:")
        print("python app/main.py")
        return
    
    print("✅ Server is running")
    
    # Run tests
    tests = [
        test_mark_watched,
        test_watched_status,
        test_unmark_watched,
        test_watched_movies_list
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print("\n" + "=" * 40)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The watched movies feature is working correctly.")
    else:
        print("⚠️  Some tests failed. Please check the implementation.")

if __name__ == "__main__":
    main() 
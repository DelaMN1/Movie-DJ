#!/usr/bin/env python3
"""
Simple API test to check if the mark-watched endpoint works with tmdb_id only
"""

import requests
import json

BASE_URL = 'http://127.0.0.1:5000'

def test_api_directly():
    """Test the API endpoint directly"""
    
    # Test data with empty movie_id but valid tmdb_id
    test_data = {
        'movie_id': '',  # Empty string
        'tmdb_id': 1128559
    }
    
    print(f"Testing API with data: {test_data}")
    
    response = requests.post(
        f'{BASE_URL}/api/mark-watched',
        json=test_data,
        headers={'Content-Type': 'application/json'}
    )
    
    print(f"Response status: {response.status_code}")
    print(f"Response headers: {dict(response.headers)}")
    print(f"Response text: {response.text}")
    
    return response.status_code, response.text

if __name__ == '__main__':
    print("🧪 Testing API endpoint directly...")
    status, text = test_api_directly()
    
    if status == 401:
        print("❌ Authentication required - this is expected for protected endpoints")
    elif status == 200:
        print("✅ API endpoint responded successfully!")
    else:
        print(f"❌ Unexpected status code: {status}")

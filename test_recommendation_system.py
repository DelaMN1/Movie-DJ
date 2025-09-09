#!/usr/bin/env python3
"""
Test script for the Movie DJ recommendation system.
This script tests the key functionality including:
1. Marking movies as watched
2. Training the recommendation model
3. Generating AI recommendations
4. Database operations
"""

import os
import sys
import requests
import json
import time
from datetime import datetime

# Add the app directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

def test_api_endpoints():
    """Test the API endpoints for the recommendation system"""
    base_url = "http://127.0.0.1:5000"
    
    print("🧪 Testing Movie DJ Recommendation System")
    print("=" * 50)
    
    # Test 1: Check if server is running
    print("\n1. Testing server connectivity...")
    try:
        response = requests.get(f"{base_url}/status", timeout=5)
        if response.status_code == 200:
            print("✅ Server is running")
            status_data = response.json()
            print(f"   - Dataset loaded: {status_data.get('status', {}).get('dataset_loaded', False)}")
            print(f"   - Model trained: {status_data.get('status', {}).get('model_trained', False)}")
        else:
            print(f"❌ Server returned status code: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Cannot connect to server: {e}")
        print("   Make sure the Flask app is running with: python run.py")
        return False
    
    # Test 2: Test database health
    print("\n2. Testing database health...")
    try:
        response = requests.get(f"{base_url}/api/health/database", timeout=5)
        if response.status_code == 200:
            health_data = response.json()
            print("✅ Database is healthy")
            print(f"   - Total tables: {health_data.get('total_tables', 0)}")
            print(f"   - Critical tables present: {health_data.get('critical_tables_present', False)}")
            
            if not health_data.get('critical_tables_present', False):
                print("   ⚠️  Some critical tables are missing")
        else:
            print(f"❌ Database health check failed: {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"❌ Database health check error: {e}")
    
    # Test 3: Test TMDB API integration
    print("\n3. Testing TMDB API integration...")
    try:
        response = requests.get(f"{base_url}/api/genres", timeout=10)
        if response.status_code == 200:
            genres_data = response.json()
            print("✅ TMDB API is working")
            print(f"   - Genres available: {len(genres_data.get('genres', {}))}")
        else:
            print(f"❌ TMDB API test failed: {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"❌ TMDB API test error: {e}")
    
    # Test 4: Test movie search
    print("\n4. Testing movie search...")
    try:
        search_data = {"query": "Inception"}
        response = requests.post(f"{base_url}/api/search", json=search_data, timeout=10)
        if response.status_code == 200:
            search_results = response.json()
            print("✅ Movie search is working")
            print(f"   - Found {len(search_results.get('movies', []))} movies for 'Inception'")
        else:
            print(f"❌ Movie search failed: {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"❌ Movie search error: {e}")
    
    return True

def test_recommendation_model():
    """Test the recommendation model training"""
    print("\n5. Testing recommendation model...")
    
    try:
        # Import the alternative trainer
        from train_model_alternative import AlternativeMovieRecommendationTrainer
        
        # Create trainer instance
        trainer = AlternativeMovieRecommendationTrainer()
        
        # Test data loading
        print("   - Testing data loading...")
        df = trainer.load_watched_data()
        if df.empty:
            print("   ⚠️  No watched movies data found - this is normal for a new installation")
            print("   💡 Watch some movies first to generate recommendations")
        else:
            print(f"   ✅ Loaded {len(df)} watched movie records")
            print(f"   ✅ Data from {df['user_id'].nunique()} users")
            print(f"   ✅ Data for {df['movie_id'].nunique()} movies")
            
            # Test model training (only if we have data)
            if len(df) >= 5:  # Need some minimum data
                print("   - Testing model training...")
                success = trainer.train_model('cosine')  # Quick test with cosine similarity
                if success:
                    print("   ✅ Model training successful")
                    
                    # Test recommendation generation
                    print("   - Testing recommendation generation...")
                    recommendations = trainer.generate_recommendations(top_n=5)
                    if recommendations:
                        print(f"   ✅ Generated recommendations for {len(recommendations)} users")
                    else:
                        print("   ⚠️  No recommendations generated")
                else:
                    print("   ❌ Model training failed")
            else:
                print("   ⚠️  Not enough data for model training")
        
    except ImportError as e:
        print(f"   ❌ Could not import trainer: {e}")
        print("   💡 Make sure scikit-learn is installed: pip install scikit-learn")
    except Exception as e:
        print(f"   ❌ Recommendation model test failed: {e}")

def test_ai_recommendations():
    """Test AI recommendation generation"""
    print("\n6. Testing AI recommendations...")
    
    try:
        # Import the AI service
        from app.backend.services.ai_recommendation_service import ai_recommendation_service
        
        # Test with a sample user (assuming user ID 1 exists)
        user_id = 1
        result = ai_recommendation_service.generate_recommendations_from_watched(user_id, 3)
        
        if result.get('success'):
            print("✅ AI recommendations generated successfully")
            print(f"   - Generated {len(result.get('recommendations', []))} recommendations")
            print(f"   - Based on {result.get('based_on_count', 0)} watched movies")
        else:
            print("⚠️  AI recommendations failed (this is normal if no watched movies)")
            print(f"   - Message: {result.get('message', 'Unknown error')}")
        
    except Exception as e:
        print(f"❌ AI recommendations test failed: {e}")

def test_watched_movies_functionality():
    """Test the watched movies functionality"""
    print("\n7. Testing watched movies functionality...")
    
    try:
        # Test getting watched movies
        response = requests.get("http://127.0.0.1:5000/api/watched-movies?per_page=5", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print("✅ Watched movies API is working")
            print(f"   - Total watched movies: {data.get('pagination', {}).get('total', 0)}")
            print(f"   - Movies in current page: {len(data.get('watched_movies', []))}")
        else:
            print(f"❌ Watched movies API failed: {response.status_code}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Watched movies test error: {e}")

def main():
    """Main test function"""
    print("🎬 Movie DJ Recommendation System Test")
    print("=" * 50)
    print(f"Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Test API endpoints
    if not test_api_endpoints():
        print("\n❌ API tests failed. Please start the Flask application first.")
        return
    
    # Test recommendation model
    test_recommendation_model()
    
    # Test AI recommendations
    test_ai_recommendations()
    
    # Test watched movies functionality
    test_watched_movies_functionality()
    
    print("\n" + "=" * 50)
    print("🎉 Test completed!")
    print("\nNext steps:")
    print("1. Start the Flask app: python run.py")
    print("2. Visit http://127.0.0.1:5000")
    print("3. Log in with demo/demo123")
    print("4. Mark some movies as watched")
    print("5. Visit /recommendations to see AI recommendations")
    print("6. Run the training script: python train_model_alternative.py")

if __name__ == "__main__":
    main() 
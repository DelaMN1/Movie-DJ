#!/usr/bin/env python3
"""
Test script for AI recommendation service
"""

import os
import sys
from pathlib import Path

# Add the app directory to the Python path
app_dir = Path(__file__).parent / 'app'
sys.path.insert(0, str(app_dir))

# Import only what we need, avoiding problematic imports
from backend import create_app
from backend.services.ai_recommendation_service import ai_recommendation_service
from app.backend.database import db, UserWatchedMovie, Movie
from backend.models.user import User

def test_ai_service():
    """Test the AI recommendation service directly"""
    try:
        app = create_app()
        
        with app.app_context():
            print("🧪 Testing AI Recommendation Service...")
            
            # Check OpenAI API key
            api_key = app.config.get('OPENAI_API_KEY')
            if api_key:
                print(f"✅ OpenAI API key is configured (length: {len(api_key)})")
            else:
                print("⚠️  OpenAI API key is not configured")
                print("   The AI service will use fallback recommendations")
            
            # Get demo user
            user = User.query.filter_by(username='demo').first()
            if not user:
                print("❌ Demo user not found")
                return
            
            print(f"✅ Found user: {user.username}")
            
            # Check watched movies
            watched_movies = UserWatchedMovie.query.filter_by(user_id=user.id).all()
            print(f"📊 User has watched {len(watched_movies)} movies")
            
            if not watched_movies:
                print("⚠️  User has no watched movies")
                print("   Please mark some movies as watched first")
                return
            
            # Show some watched movies
            print("\n📺 Watched Movies:")
            for i, watched in enumerate(watched_movies[:5]):
                movie = Movie.query.get(watched.movie_id)
                if movie:
                    print(f"  {i+1}. {movie.title} (TMDB: {watched.tmdb_id})")
            
            # Test AI service initialization
            print("\n🤖 Testing AI Service...")
            try:
                # Initialize the service
                ai_recommendation_service._initialize_client()
                
                if ai_recommendation_service.client:
                    print("✅ OpenAI client initialized successfully")
                else:
                    print("⚠️  OpenAI client not available, will use fallback")
                
                # Test recommendation generation
                print("\n🎯 Generating recommendations...")
                result = ai_recommendation_service.generate_recommendations_from_watched(user.id, count=3)
                
                if result['success']:
                    print(f"✅ Generated {len(result['recommendations'])} recommendations")
                    print(f"📝 Message: {result['message']}")
                    
                    # Show recommendations
                    print("\n🎬 Recommendations:")
                    for i, rec in enumerate(result['recommendations']):
                        movie = rec['movie']
                        print(f"  {i+1}. {movie.get('title', 'Unknown')}")
                        print(f"     Commentary: {rec['commentary'][:100]}...")
                        print(f"     Confidence: {rec.get('confidence_score', 'N/A')}")
                        print()
                else:
                    print(f"❌ Failed to generate recommendations: {result['message']}")
                
            except Exception as e:
                print(f"❌ Error testing AI service: {e}")
                import traceback
                traceback.print_exc()
            
            print("\n🎉 AI Service Test Complete!")
            
    except Exception as e:
        print(f"❌ Error in test: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_ai_service() 
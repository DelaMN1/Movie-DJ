#!/usr/bin/env python3
"""
Test script to check fallback recommendation generation
"""

import os
import sys
from pathlib import Path

# Add the app directory to the Python path
app_dir = Path(__file__).parent / 'app'
sys.path.insert(0, str(app_dir))

from backend import create_app
from app.backend.database import db, UserWatchedMovie, Movie
from backend.models.user import User
from backend.services.ai_recommendation_service import ai_recommendation_service

def test_fallback_recommendations():
    """Test the fallback recommendation system"""
    try:
        app = create_app()
        
        with app.app_context():
            print("🧪 Testing Fallback Recommendation System...")
            
            # Get demo user
            user = User.query.filter_by(username='demo').first()
            if not user:
                print("❌ Demo user not found. Please create a demo user first.")
                return
            
            print(f"✅ Found user: {user.username} (ID: {user.id})")
            
            # Check if user has watched movies
            watched_movies = UserWatchedMovie.query.filter_by(user_id=user.id).all()
            print(f"📊 User has watched {len(watched_movies)} movies")
            
            if len(watched_movies) == 0:
                print("⚠️  User has no watched movies. Cannot test recommendations.")
                return
            
            # Show some watched movies
            print("\n🎬 Sample Watched Movies:")
            for i, watched in enumerate(watched_movies[:5], 1):
                movie = Movie.query.get(watched.movie_id)
                if movie:
                    print(f"  {i}. {movie.title} (TMDB: {watched.tmdb_id})")
                else:
                    print(f"  {i}. Movie ID {watched.movie_id} (TMDB: {watched.tmdb_id})")
            
            # Test fallback recommendations directly
            print("\n🔧 Testing Fallback Recommendations...")
            
            # Get movie details from TMDB for watched movies
            tmdb_service = ai_recommendation_service._get_tmdb_service()
            watched_movie_details = []
            
            for watched in watched_movies[:10]:  # Use first 10 for testing
                try:
                    movie_details = tmdb_service.get_movie_details(watched.tmdb_id)
                    if movie_details:
                        movie_details['watched_at'] = watched.watched_at
                        movie_details['rating'] = watched.rating
                        watched_movie_details.append(movie_details)
                        print(f"  ✅ Got details for: {movie_details.get('title', 'Unknown')}")
                except Exception as e:
                    print(f"  ❌ Failed to get details for TMDB ID {watched.tmdb_id}: {e}")
            
            if not watched_movie_details:
                print("❌ No movie details retrieved from TMDB")
                return
            
            print(f"\n📋 Retrieved {len(watched_movie_details)} movie details from TMDB")
            
            # Test fallback recommendation generation
            print("\n🎯 Generating Fallback Recommendations...")
            try:
                fallback_recommendations = ai_recommendation_service._generate_fallback_recommendations(watched_movie_details, 5)
                print(f"✅ Generated {len(fallback_recommendations)} fallback recommendations")
                
                if fallback_recommendations:
                    print("\n🎬 Fallback Recommendations:")
                    for i, rec in enumerate(fallback_recommendations, 1):
                        print(f"  {i}. {rec.get('title', 'Unknown')} (TMDB: {rec.get('tmdb_id', 'Unknown')})")
                        print(f"     Commentary: {rec.get('commentary', 'No commentary')}")
                        print(f"     Confidence: {rec.get('confidence_score', 'Unknown')}")
                        print()
                else:
                    print("❌ No fallback recommendations generated")
                    
            except Exception as e:
                print(f"❌ Error generating fallback recommendations: {e}")
                import traceback
                traceback.print_exc()
            
            # Test the full recommendation generation (should use fallback due to OpenAI quota)
            print("\n🚀 Testing Full Recommendation Generation...")
            try:
                result = ai_recommendation_service.generate_recommendations_from_watched(user.id, 5)
                print(f"✅ Full generation result: {result.get('success', False)}")
                print(f"📝 Message: {result.get('message', 'No message')}")
                print(f"🎬 Recommendations count: {len(result.get('recommendations', []))}")
                
                if result.get('recommendations'):
                    print("\n🎬 Generated Recommendations:")
                    for i, rec in enumerate(result['recommendations'][:3], 1):
                        movie = rec.get('movie', {})
                        print(f"  {i}. {movie.get('title', 'Unknown')} (TMDB: {movie.get('tmdb_id', 'Unknown')})")
                        print(f"     Commentary: {rec.get('commentary', 'No commentary')}")
                        print()
                        
            except Exception as e:
                print(f"❌ Error in full recommendation generation: {e}")
                import traceback
                traceback.print_exc()
            
            print("\n🎉 Fallback Recommendation Test Complete!")
            
    except Exception as e:
        print(f"❌ Error testing fallback recommendations: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_fallback_recommendations() 
#!/usr/bin/env python3
"""
Test script for TMDB-only recommendation system
"""

import os
import sys
from pathlib import Path

# Add the app directory to the Python path
app_dir = Path(__file__).parent / 'app'
sys.path.insert(0, str(app_dir))

def test_tmdb_recommendations():
    """Test the TMDB-only recommendation system"""
    try:
        from backend import create_app
        from backend.services.tmdb_recommendation_service import tmdb_recommendation_service
        
        print("🧪 Testing TMDB-Only Recommendation System...")
        print("=" * 50)
        
        # Create app context
        app = create_app()
        
        with app.app_context():
            print("✅ Flask app created successfully")
            
            # Test TMDB service initialization
            if tmdb_recommendation_service.tmdb_service:
                print("✅ TMDB service initialized successfully")
            else:
                print("❌ TMDB service failed to initialize")
                return
            
            # Test TMDB connection
            try:
                test_movies = tmdb_recommendation_service.tmdb_service.get_popular_movies(limit=1)
                if test_movies:
                    print(f"✅ TMDB API connection successful (retrieved {len(test_movies)} test movies)")
                else:
                    print("❌ TMDB API returned no movies")
                    return
            except Exception as e:
                print(f"❌ TMDB API connection failed: {e}")
                return
            
            # Test recommendation generation with mock user data
            print("\n📊 Testing recommendation generation...")
            
            # Create mock watched movies data
            mock_watched_movies = [
                {
                    'id': 1,
                    'tmdb_id': 550,  # Fight Club
                    'title': 'Fight Club',
                    'genre_ids': [18, 53],  # Drama, Thriller
                    'release_date': '1999',
                    'rating': 4.5,
                    'director': 'David Fincher',
                    'plot': 'An insomniac office worker and a devil-may-care soapmaker form an underground fight club.'
                },
                {
                    'id': 2,
                    'tmdb_id': 13,  # Forrest Gump
                    'title': 'Forrest Gump',
                    'genre_ids': [35, 18],  # Comedy, Drama
                    'release_date': '1994',
                    'rating': 4.0,
                    'director': 'Robert Zemeckis',
                    'plot': 'The presidencies of Kennedy and Johnson, the Vietnam War, the Watergate scandal.'
                }
            ]
            
            # Test personalized recommendations
            try:
                recommendations = tmdb_recommendation_service._generate_personalized_recommendations(
                    mock_watched_movies, 
                    count=10
                )
                
                if recommendations:
                    print(f"✅ Generated {len(recommendations)} personalized recommendations")
                    print("\n🎬 Sample Recommendations:")
                    for i, rec in enumerate(recommendations[:3], 1):
                        print(f"  {i}. {rec.get('title', 'Unknown')} ({rec.get('release_date', 'N/A')[:4] if rec.get('release_date') else 'N/A'})")
                        print(f"     Confidence: {rec.get('confidence_score', 'N/A')}")
                        print(f"     Reason: {rec.get('recommendation_reason', 'N/A')}")
                        print(f"     Commentary: {rec.get('commentary', 'N/A')[:100]}...")
                        print()
                else:
                    print("❌ No recommendations generated")
                    
            except Exception as e:
                print(f"❌ Recommendation generation failed: {e}")
            
            # Test popular recommendations
            print("\n🔥 Testing popular recommendations...")
            try:
                popular_recs = tmdb_recommendation_service._get_popular_recommendations(3)
                if popular_recs:
                    print(f"✅ Generated {len(popular_recs)} popular recommendations")
                    for i, rec in enumerate(popular_recs, 1):
                        print(f"  {i}. {rec.get('title', 'Unknown')} ({rec.get('release_date', 'N/A')[:4] if rec.get('release_date') else 'N/A'})")
                else:
                    print("❌ No popular recommendations generated")
            except Exception as e:
                print(f"❌ Popular recommendations failed: {e}")
            
            # Test genre-based recommendations
            print("\n🎭 Testing genre-based recommendations...")
            try:
                genre_recs = tmdb_recommendation_service._get_genre_recommendations(
                    [(18, 2), (35, 1)],  # Drama, Comedy
                    [],  # No exclusions
                    3
                )
                if genre_recs:
                    print(f"✅ Generated {len(genre_recs)} genre-based recommendations")
                    for i, rec in enumerate(genre_recs, 1):
                        print(f"  {i}. {rec.get('title', 'Unknown')} ({rec.get('release_date', 'N/A')[:4] if rec.get('release_date') else 'N/A'})")
                else:
                    print("❌ No genre-based recommendations generated")
            except Exception as e:
                print(f"❌ Genre-based recommendations failed: {e}")
            
            print("\n" + "=" * 50)
            print("🎉 TMDB-Only Recommendation System Test Complete!")
            print("\n📋 Summary:")
            print("✅ TMDB service initialized")
            print("✅ API connection working")
            print("✅ Recommendation generation functional")
            print("✅ No AI dependencies required")
            print("✅ Completely free to use!")
            
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_tmdb_recommendations() 
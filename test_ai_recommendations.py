#!/usr/bin/env python3
"""
Test script for AI recommendation system
"""

import os
import sys
from pathlib import Path

# Add the app directory to the Python path
app_dir = Path(__file__).parent / 'app'
sys.path.insert(0, str(app_dir))

from backend import create_app
from backend.models import db, User, UserWatchedMovie, Recommendation
from backend.services.ai_recommendation_service import ai_recommendation_service

def test_ai_recommendations():
    """Test the AI recommendation system"""
    try:
        app = create_app()
        
        with app.app_context():
            print("🧪 Testing AI Recommendation System...")
            
            # Get demo user
            user = User.query.filter_by(username='demo').first()
            if not user:
                print("❌ Demo user not found. Please create a demo user first.")
                return
            
            print(f"✅ Found user: {user.username}")
            
            # Check if user has watched movies
            watched_count = UserWatchedMovie.query.filter_by(user_id=user.id).count()
            print(f"📊 User has watched {watched_count} movies")
            
            if watched_count == 0:
                print("⚠️  User has no watched movies. Please mark some movies as watched first.")
                print("   You can do this by visiting the genre pages and clicking 'Mark as Watched'")
                return
            
            # Test AI recommendation generation
            print("\n🤖 Generating AI recommendations...")
            result = ai_recommendation_service.generate_recommendations_from_watched(user.id, count=5)
            
            if result['success']:
                print(f"✅ Successfully generated {len(result['recommendations'])} recommendations")
                print(f"📝 Message: {result['message']}")
                
                # Display recommendations
                print("\n🎬 Generated Recommendations:")
                for i, rec in enumerate(result['recommendations'], 1):
                    movie = rec['movie']
                    print(f"  {i}. {movie.get('title', 'Unknown')} ({movie.get('release_date', 'Unknown')[:4] if movie.get('release_date') else 'Unknown'})")
                    print(f"     Confidence: {rec.get('confidence_score', 0):.1%}")
                    print(f"     Commentary: {rec['commentary'][:100]}...")
                    print()
                
                # Test feedback recording
                if result['recommendations']:
                    print("📝 Testing feedback recording...")
                    first_rec = result['recommendations'][0]
                    success = ai_recommendation_service.record_user_feedback(
                        user.id, first_rec['id'], 'like'
                    )
                    
                    if success:
                        print("✅ Successfully recorded user feedback")
                    else:
                        print("❌ Failed to record user feedback")
                
            else:
                print(f"❌ Failed to generate recommendations: {result['message']}")
            
            # Show user stats
            print("\n📊 User Statistics:")
            total_recs = Recommendation.query.filter_by(user_id=user.id).count()
            liked_recs = Recommendation.query.filter_by(user_id=user.id, action='like').count()
            disliked_recs = Recommendation.query.filter_by(user_id=user.id, action='dislike').count()
            
            print(f"  Total recommendations: {total_recs}")
            print(f"  Liked: {liked_recs}")
            print(f"  Disliked: {disliked_recs}")
            
            if total_recs > 0:
                engagement_rate = ((liked_recs + disliked_recs) / total_recs) * 100
                print(f"  Engagement rate: {engagement_rate:.1f}%")
            
            print("\n🎉 AI Recommendation System Test Complete!")
            
    except Exception as e:
        print(f"❌ Error testing AI recommendations: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_ai_recommendations() 
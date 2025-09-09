#!/usr/bin/env python3
"""
Simple test script for AI recommendation system (avoids scikit-learn import issues)
"""

import os
import sys
from pathlib import Path

# Add the app directory to the Python path
app_dir = Path(__file__).parent / 'app'
sys.path.insert(0, str(app_dir))

# Import only what we need, avoiding problematic imports
from backend import create_app
from app.backend.database import db, UserWatchedMovie, Recommendation
from backend.models.user import User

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
            
            # Test database connectivity and basic functionality
            print("\n🔍 Testing database connectivity...")
            
            # Check if Recommendation table exists and has the new fields
            try:
                # Test creating a sample recommendation
                sample_rec = Recommendation(
                    user_id=user.id,
                    movie_id=1,  # Assuming movie ID 1 exists
                    ai_commentary="Test commentary",
                    action='none'
                )
                db.session.add(sample_rec)
                db.session.commit()
                print("✅ Successfully created test recommendation")
                
                # Clean up
                db.session.delete(sample_rec)
                db.session.commit()
                print("✅ Successfully cleaned up test recommendation")
                
            except Exception as e:
                print(f"❌ Database test failed: {e}")
                return
            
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
            
            # Test routes availability
            print("\n🌐 Testing route availability...")
            try:
                with app.test_client() as client:
                    # Test the recommendations page route
                    response = client.get('/ai-recommendations/recommendations-page')
                    if response.status_code == 302:  # Redirect to login
                        print("✅ AI recommendations page route exists (requires login)")
                    else:
                        print(f"⚠️  Unexpected response: {response.status_code}")
                        
            except Exception as e:
                print(f"❌ Route test failed: {e}")
            
            print("\n🎉 Basic AI Recommendation System Test Complete!")
            print("\n📝 Next Steps:")
            print("1. Start the Flask application: python run.py")
            print("2. Log in as demo user (demo/demo123)")
            print("3. Mark some movies as watched")
            print("4. Visit the AI recommendations page")
            print("5. Test the full AI recommendation functionality")
            
    except Exception as e:
        print(f"❌ Error testing AI recommendations: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_ai_recommendations() 
#!/usr/bin/env python3
"""
Check watched movies in the database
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

def check_watched_movies():
    """Check watched movies in the database"""
    try:
        app = create_app()
        
        with app.app_context():
            print("🔍 Checking Watched Movies in Database...")
            
            # Check all users
            users = User.query.all()
            print(f"📊 Found {len(users)} users in database")
            
            for user in users:
                print(f"\n👤 User: {user.username} (ID: {user.id})")
                
                # Check watched movies for this user
                watched_movies = UserWatchedMovie.query.filter_by(user_id=user.id).all()
                print(f"   📺 Watched movies: {len(watched_movies)}")
                
                if watched_movies:
                    print("   🎬 Watched Movies List:")
                    for i, watched in enumerate(watched_movies, 1):
                        movie = Movie.query.get(watched.movie_id)
                        if movie:
                            print(f"     {i}. {movie.title} (TMDB: {watched.tmdb_id})")
                        else:
                            print(f"     {i}. Movie ID {watched.movie_id} (TMDB: {watched.tmdb_id}) - Movie not found!")
                else:
                    print("   ⚠️  No watched movies found")
            
            # Check total movies in database
            total_movies = Movie.query.count()
            print(f"\n📚 Total movies in database: {total_movies}")
            
            # Check recommendations table structure
            print("\n🔧 Checking Recommendations Table Structure...")
            try:
                # Try to query recommendations to see if the table structure is correct
                recommendations = Recommendation.query.limit(1).all()
                print("   ✅ Recommendations table is accessible")
                
                # Check if feedback_at column exists by trying to access it
                if recommendations:
                    rec = recommendations[0]
                    feedback_at = getattr(rec, 'feedback_at', None)
                    print(f"   ✅ feedback_at column exists: {feedback_at is not None}")
                else:
                    print("   ℹ️  No recommendations in database yet")
                    
            except Exception as e:
                print(f"   ❌ Error accessing recommendations table: {e}")
            
            print("\n🎉 Database Check Complete!")
            
    except Exception as e:
        print(f"❌ Error checking database: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    check_watched_movies() 
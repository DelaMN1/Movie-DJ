#!/usr/bin/env python3
"""
Check what recommendations are in the database
"""

import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

from app.backend import create_app
from app.backend.database import db
from app.backend.models import User, UserWatchedMovie, Recommendation

def check_recommendations():
    """Check recommendations in database"""
    app = create_app()
    
    with app.app_context():
        print("🔍 Checking Database Recommendations")
        print("=" * 50)
        
        # Check users
        users = User.query.all()
        print(f"\n👥 Users in database: {len(users)}")
        for user in users:
            print(f"   - User {user.id}: {user.username} ({user.email})")
        
        # Check watched movies
        watched_movies = UserWatchedMovie.query.all()
        print(f"\n🎬 Watched movies: {len(watched_movies)}")
        for wm in watched_movies:
            print(f"   - User {wm.user_id}: {wm.movie_id} (TMDB: {wm.tmdb_id})")
        
        # Check recommendations
        recommendations = Recommendation.query.all()
        print(f"\n💡 Recommendations: {len(recommendations)}")
        for rec in recommendations:
            movie_title = rec.movie.title if rec.movie else "Unknown"
            print(f"   - User {rec.user_id}: {movie_title} - {rec.ai_commentary[:50]}...")
        
        # Check specific user (assuming you're logged in as user 1)
        user_id = 1
        user_recommendations = Recommendation.query.filter_by(user_id=user_id).all()
        print(f"\n🎯 Recommendations for User {user_id}: {len(user_recommendations)}")
        for rec in user_recommendations:
            movie_title = rec.movie.title if rec.movie else "Unknown"
            print(f"   - {movie_title} - {rec.ai_commentary[:50]}...")
        
        # Check watched movies for user 1
        user_watched = UserWatchedMovie.query.filter_by(user_id=user_id).all()
        print(f"\n👀 Watched movies for User {user_id}: {len(user_watched)}")
        for wm in user_watched:
            print(f"   - {wm.movie_id} (TMDB: {wm.tmdb_id})")

if __name__ == "__main__":
    check_recommendations() 
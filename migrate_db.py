#!/usr/bin/env python3
"""
Database migration script to update the database schema.
"""

import os
import sys
from pathlib import Path

# Add the app directory to the Python path
app_dir = Path(__file__).parent / 'app'
sys.path.insert(0, str(app_dir))

from backend import create_app
from app.backend.database import db, UserWatchedMovie, Recommendation, Movie
from backend.models.user import User

def create_tables():
    """Create all database tables."""
    try:
        app = create_app()
        
        with app.app_context():
            print("Creating database tables...")
            
            # Create all tables
            db.create_all()
            
            print("✅ Database tables created successfully!")
            
            # Verify tables exist
            inspector = db.inspect(db.engine)
            tables = inspector.get_table_names()
            
            required_tables = ['users', 'movies', 'user_watched_movies', 'user_selections', 'recommendations']
            
            print("\n📋 Database tables:")
            for table in tables:
                status = "✅" if table in required_tables else "ℹ️"
                print(f"  {status} {table}")
            
            # Check if UserWatchedMovie table has correct structure
            if 'user_watched_movies' in tables:
                columns = inspector.get_columns('user_watched_movies')
                column_names = [col['name'] for col in columns]
                
                required_columns = ['id', 'user_id', 'movie_id', 'tmdb_id', 'watched_at', 'rating', 'notes']
                
                print("\n📋 UserWatchedMovie table columns:")
                for col in required_columns:
                    status = "✅" if col in column_names else "❌"
                    print(f"  {status} {col}")
            
            print("\n🎉 Database setup complete!")
            
    except Exception as e:
        print(f"❌ Error creating database tables: {e}")
        print("\n🔧 Troubleshooting tips:")
        print("1. Make sure you're in the correct directory")
        print("2. Check that all dependencies are installed: pip install -r requirements.txt")
        print("3. Verify your database configuration in app/backend/config.py")
        print("4. Try running the Flask app directly: python app/main.py")
        return False
    
    return True

if __name__ == '__main__':
    create_tables() 
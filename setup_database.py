#!/usr/bin/env python3
"""
Simple database setup script for Movie DJ app.
This script verifies that the database tables exist and are properly configured.
"""

import os
import sys
from pathlib import Path

# Add the app directory to the Python path
app_dir = Path(__file__).parent / 'app'
sys.path.insert(0, str(app_dir))

def check_database():
    """Check if database tables exist and are properly configured."""
    try:
        from backend import create_app
        from backend.models import db
        
        app = create_app()
        
        with app.app_context():
            print("🔍 Checking database configuration...")
            
            # Check if we can connect to the database
            try:
                with db.engine.connect() as conn:
                    conn.execute(db.text("SELECT 1"))
                print("✅ Database connection successful")
            except Exception as e:
                print(f"❌ Database connection failed: {e}")
                return False
            
            # Check if tables exist
            inspector = db.inspect(db.engine)
            tables = inspector.get_table_names()
            
            required_tables = ['users', 'movies', 'user_watched_movies', 'user_selections', 'recommendations']
            
            print("\n📋 Database tables:")
            missing_tables = []
            for table in required_tables:
                if table in tables:
                    print(f"  ✅ {table}")
                else:
                    print(f"  ❌ {table} (missing)")
                    missing_tables.append(table)
            
            if missing_tables:
                print(f"\n⚠️  Missing tables: {', '.join(missing_tables)}")
                print("Creating missing tables...")
                
                # Create all tables
                db.create_all()
                
                # Verify again
                inspector = db.inspect(db.engine)
                tables = inspector.get_table_names()
                
                print("\n📋 Database tables after creation:")
                for table in required_tables:
                    status = "✅" if table in tables else "❌"
                    print(f"  {status} {table}")
            
            # Check UserWatchedMovie table structure
            if 'user_watched_movies' in tables:
                columns = inspector.get_columns('user_watched_movies')
                column_names = [col['name'] for col in columns]
                
                required_columns = ['id', 'user_id', 'movie_id', 'tmdb_id', 'watched_at', 'rating', 'notes']
                
                print("\n📋 UserWatchedMovie table columns:")
                for col in required_columns:
                    status = "✅" if col in column_names else "❌"
                    print(f"  {status} {col}")
            
            print("\n🎉 Database setup verification complete!")
            return True
            
    except Exception as e:
        print(f"❌ Error checking database: {e}")
        print("\n🔧 Troubleshooting tips:")
        print("1. Make sure you're in the correct directory")
        print("2. Check that all dependencies are installed: pip install -r requirements.txt")
        print("3. Verify your database configuration in app/backend/config.py")
        print("4. Try running the Flask app directly: python app/main.py")
        return False

def main():
    """Main function to run database setup."""
    print("🎬 Movie DJ Database Setup")
    print("=" * 40)
    
    success = check_database()
    
    if success:
        print("\n✅ Database is ready for the watched movies feature!")
        print("\n🚀 Next steps:")
        print("1. Start the Flask application: python app/main.py")
        print("2. Log in with demo user (username: demo, password: demo123)")
        print("3. Navigate to a genre page (e.g., /genre/28 for Action movies)")
        print("4. Test the 'Mark as Watched' functionality")
    else:
        print("\n❌ Database setup failed. Please check the error messages above.")

if __name__ == '__main__':
    main() 
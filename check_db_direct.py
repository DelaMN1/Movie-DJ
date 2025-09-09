#!/usr/bin/env python3
"""
Direct database check using SQLite
"""

import sqlite3
import os

def check_database_direct():
    """Check database directly using SQLite"""
    
    db_path = "instance/movie_dj.db"
    
    if not os.path.exists(db_path):
        print(f"❌ Database file not found: {db_path}")
        return
    
    print(f"🔍 Checking database directly: {db_path}")
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        print(f"📋 Tables in database: {[table[0] for table in tables]}")
        
        # Check users
        cursor.execute("SELECT id, username, email FROM users;")
        users = cursor.fetchall()
        print(f"\n👥 Users in database: {len(users)}")
        for user in users:
            print(f"   ID: {user[0]}, Username: {user[1]}, Email: {user[2]}")
        
        # Check watched movies
        cursor.execute("SELECT user_id, movie_id, tmdb_id, watched_at FROM user_watched_movies;")
        watched_movies = cursor.fetchall()
        print(f"\n📺 Watched movies in database: {len(watched_movies)}")
        
        if watched_movies:
            print("   🎬 Watched Movies Details:")
            for watched in watched_movies:
                user_id, movie_id, tmdb_id, watched_at = watched
                print(f"     User ID: {user_id}, Movie ID: {movie_id}, TMDB ID: {tmdb_id}, Watched: {watched_at}")
        else:
            print("   ⚠️  No watched movies found")
        
        # Check movies
        cursor.execute("SELECT id, title, tmdb_id FROM movies LIMIT 10;")
        movies = cursor.fetchall()
        print(f"\n🎬 Movies in database: {len(movies)} (showing first 10)")
        for movie in movies:
            print(f"   ID: {movie[0]}, Title: {movie[1]}, TMDB ID: {movie[2]}")
        
        # Check recommendations table structure
        cursor.execute("PRAGMA table_info(recommendations);")
        columns = cursor.fetchall()
        print(f"\n🔧 Recommendations table structure:")
        for col in columns:
            print(f"   {col[1]} ({col[2]})")
        
        # Check if there are any recommendations
        cursor.execute("SELECT COUNT(*) FROM recommendations;")
        rec_count = cursor.fetchone()[0]
        print(f"\n📊 Total recommendations: {rec_count}")
        
        conn.close()
        
        print("\n🎉 Database check complete!")
        
    except Exception as e:
        print(f"❌ Error checking database: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    check_database_direct() 
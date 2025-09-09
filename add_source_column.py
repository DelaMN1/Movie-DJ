#!/usr/bin/env python3
"""
Simple script to add source column to recommendations table
"""

import sqlite3
import os

def add_source_column():
    db_path = "app/instance/movie_dj.db"
    
    if not os.path.exists(db_path):
        print(f"❌ Database file not found: {db_path}")
        return False
    
    try:
        # Connect to the database
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print("🔄 Adding source column to recommendations table...")
        
        # Check if column already exists
        cursor.execute("PRAGMA table_info(recommendations)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'source' in columns:
            print("ℹ️  Source column already exists")
        else:
            # Add the source column
            cursor.execute("ALTER TABLE recommendations ADD COLUMN source VARCHAR(50) DEFAULT 'TMDB'")
            print("✅ Successfully added source column")
            
            # Update existing records
            cursor.execute("UPDATE recommendations SET source = 'TMDB' WHERE source IS NULL")
            print("✅ Updated existing recommendations with default source")
        
        # Commit changes
        conn.commit()
        conn.close()
        
        print("🎉 Database migration completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    add_source_column() 
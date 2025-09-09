#!/usr/bin/env python3
"""
Script to add missing columns to recommendations table
"""

import sqlite3
import os

def add_missing_columns():
    db_path = "app/instance/movie_dj.db"
    
    if not os.path.exists(db_path):
        print(f"❌ Database file not found: {db_path}")
        return False
    
    try:
        # Connect to the database
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print("🔄 Adding missing columns to recommendations table...")
        
        # Check existing columns
        cursor.execute("PRAGMA table_info(recommendations)")
        columns = [column[1] for column in cursor.fetchall()]
        
        # List of columns to add
        columns_to_add = [
            ("tmdb_id", "INTEGER"),
            ("confidence_score", "REAL DEFAULT 0.7"),
            ("commentary", "TEXT"),
            ("recommendation_reason", "VARCHAR(200)"),
            ("created_at", "DATETIME DEFAULT CURRENT_TIMESTAMP")
        ]
        
        added_count = 0
        for column_name, column_type in columns_to_add:
            if column_name not in columns:
                try:
                    cursor.execute(f"ALTER TABLE recommendations ADD COLUMN {column_name} {column_type}")
                    print(f"✅ Added column: {column_name}")
                    added_count += 1
                except Exception as e:
                    print(f"⚠️  Could not add {column_name}: {e}")
            else:
                print(f"ℹ️  Column {column_name} already exists")
        
        # Commit changes
        conn.commit()
        conn.close()
        
        print(f"🎉 Database migration completed! Added {added_count} new columns.")
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    add_missing_columns() 
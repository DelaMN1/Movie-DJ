#!/usr/bin/env python3
"""
Fix the recommendations table by adding the missing feedback_at column
"""

import sqlite3
import os

def fix_recommendations_table():
    """Add the missing feedback_at column to the recommendations table"""
    
    db_path = "instance/movie_dj.db"
    
    if not os.path.exists(db_path):
        print(f"❌ Database file not found: {db_path}")
        return
    
    print(f"🔧 Fixing recommendations table in: {db_path}")
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check current table structure
        cursor.execute("PRAGMA table_info(recommendations);")
        columns = cursor.fetchall()
        column_names = [col[1] for col in columns]
        
        print(f"📋 Current columns: {column_names}")
        
        # Check if feedback_at column exists
        if 'feedback_at' not in column_names:
            print("➕ Adding feedback_at column...")
            
            # Add the feedback_at column
            cursor.execute("ALTER TABLE recommendations ADD COLUMN feedback_at DATETIME;")
            
            # Verify the column was added
            cursor.execute("PRAGMA table_info(recommendations);")
            new_columns = cursor.fetchall()
            new_column_names = [col[1] for col in new_columns]
            
            print(f"✅ New columns: {new_column_names}")
            
            if 'feedback_at' in new_column_names:
                print("✅ feedback_at column added successfully!")
            else:
                print("❌ Failed to add feedback_at column")
        else:
            print("✅ feedback_at column already exists")
        
        # Commit changes
        conn.commit()
        conn.close()
        
        print("\n🎉 Recommendations table fix complete!")
        
    except Exception as e:
        print(f"❌ Error fixing recommendations table: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    fix_recommendations_table() 
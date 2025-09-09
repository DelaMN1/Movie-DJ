#!/usr/bin/env python3
"""
Migration script to add source column to recommendations table
"""

import sys
from pathlib import Path

# Add the app directory to the Python path
app_dir = Path(__file__).parent / 'app'
sys.path.insert(0, str(app_dir))

def migrate_add_source_column():
    try:
        from backend import create_app
        from backend.database import db
        
        print("🔄 Running migration: Adding source column to recommendations table...")
        
        app = create_app()
        
        with app.app_context():
            # Add the source column
            try:
                db.engine.execute("ALTER TABLE recommendations ADD COLUMN source VARCHAR(50) DEFAULT 'TMDB'")
                print("✅ Successfully added source column to recommendations table")
                
                # Update existing records to have 'TMDB' as source
                db.engine.execute("UPDATE recommendations SET source = 'TMDB' WHERE source IS NULL")
                print("✅ Updated existing recommendations with default source")
                
            except Exception as e:
                if "duplicate column name" in str(e).lower():
                    print("ℹ️  Source column already exists")
                else:
                    print(f"❌ Error during migration: {e}")
                    return False
            
            print("🎉 Migration completed successfully!")
            return True
            
    except Exception as e:
        print(f"❌ Migration failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    migrate_add_source_column() 
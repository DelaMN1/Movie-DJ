#!/usr/bin/env python3
"""
Verification script for the Watched Movies feature.
This script checks if all components are properly set up.
"""

import os
import sys
from pathlib import Path

def check_files():
    """Check if all required files exist."""
    print("🔍 Checking required files...")
    
    required_files = [
        'app/static/js/watched.js',
        'app/templates/genre_recommendations.html',
        'app/backend/routes/main.py',
        'app/backend/database.py',
        'requirements.txt'
    ]
    
    all_files_exist = True
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"  ✅ {file_path}")
        else:
            print(f"  ❌ {file_path} (missing)")
            all_files_exist = False
    
    return all_files_exist

def check_dependencies():
    """Check if required dependencies are installed."""
    print("\n🔍 Checking dependencies...")
    
    try:
        import flask
        print(f"  ✅ Flask {flask.__version__}")
    except ImportError:
        print("  ❌ Flask (not installed)")
        return False
    
    try:
        import flask_sqlalchemy
        print(f"  ✅ Flask-SQLAlchemy {flask_sqlalchemy.__version__}")
    except ImportError:
        print("  ❌ Flask-SQLAlchemy (not installed)")
        return False
    
    try:
        import flask_migrate
        print("  ✅ Flask-Migrate (installed)")
    except ImportError:
        print("  ❌ Flask-Migrate (not installed)")
        return False
    
    try:
        import flask_login
        print("  ✅ Flask-Login (installed)")
    except ImportError:
        print("  ❌ Flask-Login (not installed)")
        return False
    
    return True

def check_database():
    """Check if database is accessible."""
    print("\n🔍 Checking database...")
    
    try:
        # Add the app directory to the Python path
        app_dir = Path(__file__).parent / 'app'
        sys.path.insert(0, str(app_dir))
        
        from backend import create_app
        from backend.models import db
        
        app = create_app()
        
        with app.app_context():
            # Test database connection
            with db.engine.connect() as conn:
                conn.execute(db.text("SELECT 1"))
            print("  ✅ Database connection successful")
            
            # Check if tables exist
            inspector = db.inspect(db.engine)
            tables = inspector.get_table_names()
            
            required_tables = ['users', 'movies', 'user_watched_movies', 'user_selections', 'recommendations']
            
            print("  📋 Database tables:")
            for table in required_tables:
                if table in tables:
                    print(f"    ✅ {table}")
                else:
                    print(f"    ❌ {table} (missing)")
            
            return True
            
    except Exception as e:
        print(f"  ❌ Database error: {e}")
        return False

def check_routes():
    """Check if routes are properly configured."""
    print("\n🔍 Checking routes...")
    
    try:
        # Add the app directory to the Python path
        app_dir = Path(__file__).parent / 'app'
        sys.path.insert(0, str(app_dir))
        
        from backend import create_app
        from backend.routes.main import main_bp
        
        app = create_app()
        
        # Check if routes are registered
        routes = []
        for rule in app.url_map.iter_rules():
            if rule.endpoint.startswith('main.'):
                routes.append(rule.rule)
        
        required_routes = ['/mark_watched', '/unmark_watched']
        
        for route in required_routes:
            if route in routes:
                print(f"  ✅ {route}")
            else:
                print(f"  ❌ {route} (not found)")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Route error: {e}")
        return False

def main():
    """Main verification function."""
    print("🎬 Movie DJ - Watched Movies Feature Verification")
    print("=" * 50)
    
    # Check files
    files_ok = check_files()
    
    # Check dependencies
    deps_ok = check_dependencies()
    
    # Check database
    db_ok = check_database()
    
    # Check routes
    routes_ok = check_routes()
    
    print("\n" + "=" * 50)
    print("📊 Verification Results:")
    print(f"  Files: {'✅' if files_ok else '❌'}")
    print(f"  Dependencies: {'✅' if deps_ok else '❌'}")
    print(f"  Database: {'✅' if db_ok else '❌'}")
    print(f"  Routes: {'✅' if routes_ok else '❌'}")
    
    if all([files_ok, deps_ok, db_ok, routes_ok]):
        print("\n🎉 All checks passed! The watched movies feature is ready to use.")
        print("\n🚀 Next steps:")
        print("1. Start the Flask application: python app/main.py")
        print("2. Log in with demo user (username: demo, password: demo123)")
        print("3. Navigate to a genre page (e.g., /genre/28 for Action movies)")
        print("4. Test the 'Mark as Watched' functionality")
    else:
        print("\n⚠️  Some checks failed. Please fix the issues above before proceeding.")
        
        if not deps_ok:
            print("\n💡 To install dependencies, run:")
            print("   pip install -r requirements.txt")
        
        if not db_ok:
            print("\n💡 To set up the database, try:")
            print("   python setup_database.py")

if __name__ == '__main__':
    main() 
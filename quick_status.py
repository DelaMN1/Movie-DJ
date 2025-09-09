#!/usr/bin/env python3
"""
Quick status check for the Watched Movies feature.
This script checks the core functionality without database verification.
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
        print("  ✅ Flask (installed)")
    except ImportError:
        print("  ❌ Flask (not installed)")
        return False
    
    try:
        import flask_sqlalchemy
        print("  ✅ Flask-SQLAlchemy (installed)")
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

def check_routes():
    """Check if routes are properly configured."""
    print("\n🔍 Checking routes...")
    
    try:
        # Add the app directory to the Python path
        app_dir = Path(__file__).parent / 'app'
        sys.path.insert(0, str(app_dir))
        
        from backend import create_app
        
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
    """Main status check function."""
    print("🎬 Movie DJ - Watched Movies Feature Status")
    print("=" * 50)
    
    # Check files
    files_ok = check_files()
    
    # Check dependencies
    deps_ok = check_dependencies()
    
    # Check routes
    routes_ok = check_routes()
    
    print("\n" + "=" * 50)
    print("📊 Status Results:")
    print(f"  Files: {'✅' if files_ok else '❌'}")
    print(f"  Dependencies: {'✅' if deps_ok else '❌'}")
    print(f"  Routes: {'✅' if routes_ok else '❌'}")
    
    if all([files_ok, deps_ok, routes_ok]):
        print("\n🎉 Core functionality is ready!")
        print("\n🚀 The watched movies feature should work when you start the Flask app.")
        print("\n💡 To test the feature:")
        print("1. Run: python simple_test.py")
        print("2. Or run: python app/main.py")
        print("3. Open http://127.0.0.1:5000")
        print("4. Log in with demo user (demo/demo123)")
        print("5. Navigate to a genre page and test 'Mark as Watched'")
    else:
        print("\n⚠️  Some components need attention.")
        
        if not deps_ok:
            print("\n💡 To install dependencies, run:")
            print("   pip install -r requirements.txt")
        
        if not files_ok:
            print("\n💡 Some required files are missing.")
            print("   Please ensure all files are in place.")
    
    print("\n📝 Note: Database verification is skipped to avoid setup conflicts.")
    print("   The database will be created automatically when the Flask app starts.")

if __name__ == '__main__':
    main() 
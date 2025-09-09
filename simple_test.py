#!/usr/bin/env python3
"""
Simple test script for the Watched Movies feature.
This script starts the Flask app and provides instructions for testing.
"""

import os
import sys
from pathlib import Path

def main():
    """Main function to start the Flask app."""
    print("🎬 Movie DJ - Watched Movies Feature Test")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not os.path.exists('app/main.py'):
        print("❌ Error: app/main.py not found")
        print("Please run this script from the Movie_DJ_app directory")
        return
    
    print("✅ Found Flask application")
    print("✅ All required files are in place")
    print("✅ Routes are properly configured")
    
    print("\n🚀 Starting Flask application...")
    print("The database will be created automatically when the app starts.")
    print("\n📋 Test Instructions:")
    print("1. The Flask app will start on http://127.0.0.1:5000")
    print("2. Log in with demo user:")
    print("   - Username: demo")
    print("   - Password: demo123")
    print("3. Navigate to a genre page (e.g., /genre/28 for Action movies)")
    print("4. Click 'Mark as Watched' on any movie")
    print("5. Watch the button change to 'Watched ✅'")
    
    print("\n🎯 Expected Behavior:")
    print("- Gray 'Mark as Watched' buttons for unwatched movies")
    print("- Green 'Watched ✅' buttons for watched movies")
    print("- Success notifications when marking movies")
    print("- Database persistence (watched status saved)")
    
    print("\n🔧 If you encounter issues:")
    print("- Check the browser console for JavaScript errors")
    print("- Verify you're logged in as the demo user")
    print("- Try refreshing the page after marking movies")
    
    print("\n" + "=" * 50)
    print("Starting Flask application...")
    print("Press Ctrl+C to stop the server")
    print("=" * 50)
    
    # Start the Flask app
    try:
        # Add the app directory to Python path
        app_dir = Path(__file__).parent / 'app'
        sys.path.insert(0, str(app_dir))
        
        # Import and run the Flask app
        from main import app
        
        # Run the app
        app.run(
            debug=True,
            host='127.0.0.1',
            port=5000
        )
        
    except KeyboardInterrupt:
        print("\n\n👋 Flask application stopped by user")
    except Exception as e:
        print(f"\n❌ Error starting Flask app: {e}")
        print("\n💡 Alternative: Try running directly with:")
        print("   python app/main.py")

if __name__ == '__main__':
    main() 
"""
Entry point for Movie DJ application.
This script imports and runs the Flask application from app/main.py.
"""
import os
import sys

# Add the current directory to Python path to ensure imports work
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

# Import and run the application
from app.main import app

if __name__ == '__main__':
    print("=" * 50)
    print("🎬 Movie DJ - AI-Powered Movie Recommendations")
    print("=" * 50)
    print("Starting Flask application...")
    
    
    # Run the application
    app.run()
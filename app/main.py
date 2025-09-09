"""
Main application module for Movie DJ.
This module creates and runs the Flask application instance.
"""
from app.backend import create_app
import os

# Create Flask application instance
app = create_app()

if __name__ == '__main__':
    # Get configuration from environment
    debug_mode = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'
    port = int(os.environ.get('FLASK_PORT', 5000))
    host = os.environ.get('FLASK_HOST', '127.0.0.1')
    
    # Run the application
    app.run(
        debug=debug_mode,
        host=host,
        port=port
    )
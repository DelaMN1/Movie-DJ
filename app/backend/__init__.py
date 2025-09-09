"""
Flask application factory and initialization.
This module creates and configures the Flask application instance.
"""
from flask import Flask
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from flask_migrate import Migrate
from app.backend.config import config
from app.backend.database import db
from app.backend.models.user import User
import os

# Ensure dotenv is loaded before creating the app
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

def create_app(config_name=None):
    """
    Application factory function that creates and configures Flask app.
    
    Args:
        config_name (str): Configuration environment name ('development', 'production')
        
    Returns:
        Flask: Configured Flask application instance
    """
    # Create Flask application instance
    app = Flask(__name__, 
                template_folder='../templates',
                static_folder='../static')
    
    # Load configuration
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'default')
    
    app.config.from_object(config[config_name])
    config[config_name].init_app(app)
    
    # Configure Flask-WTF CSRF protection
    app.config['WTF_CSRF_ENABLED'] = False  # Temporarily disabled for API testing
    app.config['WTF_CSRF_TIME_LIMIT'] = 3600  # 1 hour
    
    # Initialize database
    db.init_app(app)
    
    # Initialize Flask-Migrate
    migrate = Migrate(app, db)
    
    # Initialize CSRF protection
    csrf = CSRFProtect(app)
    
    # Initialize login manager
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'
    
    # Add Permissions Policy header to allow unload event
    @app.after_request
    def add_permissions_policy(response):
        response.headers['Permissions-Policy'] = 'unload=*'
        return response
    
    @login_manager.user_loader
    def load_user(user_id):
        """Load user by ID for Flask-Login."""
        return User.query.get(int(user_id))
    
    # Register custom Jinja2 filters
    @app.template_filter('format_number')
    def format_number(value):
        """Format numbers with appropriate suffixes (K, M, B)."""
        try:
            num = int(value)
            if num >= 1000000000:
                return f"{num / 1000000000:.1f}B"
            elif num >= 1000000:
                return f"{num / 1000000:.1f}M"
            elif num >= 1000:
                return f"{num / 1000:.1f}K"
            else:
                return str(num)
        except (ValueError, TypeError):
            return str(value)
    
    # Register blueprints
    from app.backend.routes.main import main_bp
    from app.backend.routes.auth import auth_bp
    from app.backend.routes.ai_recommendations import ai_recommendations_bp
    from app.backend.routes.tmdb_recommendations import tmdb_recommendations_bp
    
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(ai_recommendations_bp, url_prefix='/ai-recommendations')
    app.register_blueprint(tmdb_recommendations_bp)
    
    # Create database tables AFTER all models are imported via blueprints
    with app.app_context():
        db.create_all()
        
        # Create demo and admin users if they don't exist
        try:
            # Check if demo user exists
            if not User.query.filter_by(username='demo').first():
                demo_user = User.create_user(
                    username='demo',
                    email='demo@moviedj.com',
                    password='demo123',
                    first_name='Demo',
                    last_name='User'
                )
                print(f"Created demo user: {demo_user.username}")
            else:
                print("Demo user already exists")
            
            # Check if admin user exists
            if not User.query.filter_by(username='admin').first():
                admin_user = User.create_user(
                    username='admin',
                    email='admin@moviedj.com',
                    password='admin123',
                    first_name='Admin',
                    last_name='User'
                )
                print(f"Created admin user: {admin_user.username}")
            else:
                print("Admin user already exists")
                
        except Exception as e:
            print(f"Failed to create users: {e}")
    
    return app
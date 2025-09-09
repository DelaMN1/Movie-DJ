"""
User model for Movie DJ application.
Contains user authentication, profile information, and session management.
"""
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import json
from ..database import db

class User(UserMixin, db.Model):
    """User model for authentication, user management, and session handling."""
    
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=True, index=True)
    email = db.Column(db.String(120), unique=True, nullable=True, index=True)
    password_hash = db.Column(db.String(255), nullable=True)
    first_name = db.Column(db.String(50), nullable=True)
    last_name = db.Column(db.String(50), nullable=True)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    date_created = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    last_login = db.Column(db.DateTime, nullable=True)
    
    # Session-related fields (for anonymous users)
    session_id = db.Column(db.String(100), unique=True, nullable=True)
    preferences = db.Column(db.Text)  # JSON string for storing user preferences
    
    # Relationships - using string references to avoid circular imports
    selections = db.relationship('UserSelection', backref='user', lazy=True, cascade='all, delete-orphan')
    recommendations = db.relationship('Recommendation', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def __init__(self, username=None, email=None, password=None, first_name=None, last_name=None, session_id=None):
        """Initialize a new user."""
        self.username = username
        self.email = email
        if password:
            self.set_password(password)
        self.first_name = first_name
        self.last_name = last_name
        self.session_id = session_id
    
    def set_password(self, password):
        """Hash and set the user's password."""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check if the provided password matches the user's password."""
        if not self.password_hash:
            return False
        return check_password_hash(self.password_hash, password)
    
    def get_id(self):
        """Return the user ID as a string (required by Flask-Login)."""
        return str(self.id)
    
    def get_full_name(self):
        """Return the user's full name."""
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        elif self.first_name:
            return self.first_name
        elif self.username:
            return self.username
        else:
            return f"User {self.id}"
    
    def update_last_login(self):
        """Update the user's last login timestamp."""
        self.last_login = datetime.utcnow()
        db.session.commit()
    
    def set_preferences(self, preferences_dict):
        """Store preferences as JSON string"""
        self.preferences = json.dumps(preferences_dict)
    
    def get_preferences(self):
        """Retrieve preferences as dictionary"""
        if self.preferences:
            return json.loads(self.preferences)
        return {}
    
    def is_authenticated_user(self):
        """Check if this is an authenticated user (has username/email)"""
        return bool(self.username or self.email)
    
    def is_session_user(self):
        """Check if this is a session-based user (has session_id)"""
        return bool(self.session_id)
    
    def to_dict(self):
        """Convert user object to dictionary (excluding sensitive data)."""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'full_name': self.get_full_name(),
            'date_created': self.date_created.isoformat() if self.date_created else None,
            'last_login': self.last_login.isoformat() if self.last_login else None,
            'session_id': self.session_id,
            'preferences': self.get_preferences(),
            'is_authenticated': self.is_authenticated_user()
        }
    
    @staticmethod
    def create_user(username, email, password, first_name=None, last_name=None):
        """Create a new authenticated user and save to database."""
        # Check if username or email already exists
        if User.query.filter_by(username=username).first():
            raise ValueError("Username already exists")
        
        if User.query.filter_by(email=email).first():
            raise ValueError("Email already exists")
        
        # Create new user
        user = User(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name
        )
        
        db.session.add(user)
        db.session.commit()
        return user
    
    @staticmethod
    def create_session_user(session_id):
        """Create a new session-based user and save to database."""
        # Check if session_id already exists
        if User.query.filter_by(session_id=session_id).first():
            raise ValueError("Session ID already exists")
        
        # Create new session user
        user = User(session_id=session_id)
        
        db.session.add(user)
        db.session.commit()
        return user
    
    @staticmethod
    def authenticate(username_or_email, password):
        """Authenticate user by username/email and password."""
        # Try to find user by username or email
        user = User.query.filter(
            (User.username == username_or_email) | 
            (User.email == username_or_email)
        ).first()
        
        if user and user.check_password(password) and user.is_active:
            return user
        
        return None
    
    @staticmethod
    def get_by_session_id(session_id):
        """Get user by session ID."""
        return User.query.filter_by(session_id=session_id).first()
    
    def __repr__(self):
        """String representation of the user."""
        if self.username:
            return f'<User {self.username}>'
        elif self.session_id:
            return f'<SessionUser {self.session_id}>'
        else:
            return f'<User {self.id}>'
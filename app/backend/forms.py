"""
Forms for Movie DJ application.
Contains all Flask-WTF forms for user input and validation.
"""
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, BooleanField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError
from app.backend.models.user import User

class LoginForm(FlaskForm):
    """Login form for user authentication."""
    
    username_or_email = StringField(
        'Username or Email',
        validators=[
            DataRequired(message="Username or email is required"),
            Length(min=3, max=120, message="Must be between 3 and 120 characters")
        ],
        render_kw={"placeholder": "Enter your username or email"}
    )
    
    password = PasswordField(
        'Password',
        validators=[
            DataRequired(message="Password is required"),
            Length(min=6, message="Password must be at least 6 characters")
        ],
        render_kw={"placeholder": "Enter your password"}
    )
    
    remember_me = BooleanField('Remember Me')
    
    submit = SubmitField('Sign In')

class RegisterForm(FlaskForm):
    """Registration form for new user accounts."""
    
    username = StringField(
        'Username',
        validators=[
            DataRequired(message="Username is required"),
            Length(min=3, max=80, message="Username must be between 3 and 80 characters")
        ],
        render_kw={"placeholder": "Choose a username"}
    )
    
    email = StringField(
        'Email',
        validators=[
            DataRequired(message="Email is required"),
            Email(message="Please enter a valid email address"),
            Length(max=120, message="Email must be less than 120 characters")
        ],
        render_kw={"placeholder": "Enter your email address"}
    )
    
    first_name = StringField(
        'First Name',
        validators=[
            Length(max=50, message="First name must be less than 50 characters")
        ],
        render_kw={"placeholder": "Enter your first name (optional)"}
    )
    
    last_name = StringField(
        'Last Name',
        validators=[
            Length(max=50, message="Last name must be less than 50 characters")
        ],
        render_kw={"placeholder": "Enter your last name (optional)"}
    )
    
    password = PasswordField(
        'Password',
        validators=[
            DataRequired(message="Password is required"),
            Length(min=6, message="Password must be at least 6 characters")
        ],
        render_kw={"placeholder": "Create a password (min 6 characters)"}
    )
    
    confirm_password = PasswordField(
        'Confirm Password',
        validators=[
            DataRequired(message="Please confirm your password"),
            EqualTo('password', message="Passwords must match")
        ],
        render_kw={"placeholder": "Confirm your password"}
    )
    
    submit = SubmitField('Create Account')
    
    def validate_username(self, username):
        """Custom validator to check if username already exists."""
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Username already taken. Please choose a different one.')
    
    def validate_email(self, email):
        """Custom validator to check if email already exists."""
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Email already registered. Please use a different email or login.')

class MovieRecommendationForm(FlaskForm):
    """Form for movie recommendation requests."""
    
    movie_title = StringField(
        'Movie Title (optional)',
        validators=[
            Length(max=200, message="Movie title must be less than 200 characters")
        ],
        render_kw={"placeholder": "Enter a movie title or leave empty for random recommendations"}
    )
    
    submit = SubmitField('Get Recommendations')
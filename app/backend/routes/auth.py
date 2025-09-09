"""
Authentication routes for Movie DJ application.
Handles user login, registration, and logout functionality.
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from app.backend.forms import LoginForm, RegisterForm
from app.backend.models import User, db

# Create blueprint
auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """
    User login page and authentication.
    
    GET: Display login form
    POST: Process login credentials
    """
    # Redirect if user is already logged in
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    form = LoginForm()
    
    if form.validate_on_submit():
        # Authenticate user
        user = User.authenticate(
            username_or_email=form.username_or_email.data,
            password=form.password.data
        )
        
        if user:
            # Log in the user
            login_user(user, remember=form.remember_me.data)
            user.update_last_login()
            
            flash(f'Welcome back, {user.get_full_name()}!', 'success')
            
            # Redirect to next page or home with welcome animation
            next_page = request.args.get('next')
            if next_page:
                # Add welcome parameter to trigger animation
                separator = '&' if '?' in next_page else '?'
                return redirect(f"{next_page}{separator}welcome=true")
            else:
                return redirect(url_for('main.index', welcome='true'))
        else:
            flash('Invalid username/email or password. Please try again.', 'error')
    elif request.method == 'POST':
        # Form validation failed
        flash('Please check your input and try again.', 'error')
    
    return render_template('auth/login.html', form=form)

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """
    User registration page.
    
    GET: Display registration form
    POST: Process new user registration
    """
    # Redirect if user is already logged in
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    form = RegisterForm()
    
    if form.validate_on_submit():
        try:
            # Create new user
            user = User.create_user(
                username=form.username.data,
                email=form.email.data,
                password=form.password.data,
                first_name=form.first_name.data or None,
                last_name=form.last_name.data or None
            )
            
            # Auto-login the new user
            login_user(user)
            user.update_last_login()
            
            flash(f'Welcome to Movie DJ, {user.get_full_name()}! Your account has been created successfully.', 'success')
            return redirect(url_for('main.index', welcome='true'))
            
        except ValueError as e:
            flash(str(e), 'error')
        except Exception as e:
            flash('An error occurred during registration. Please try again.', 'error')
            db.session.rollback()
    
    return render_template('auth/register.html', form=form)

@auth_bp.route('/logout')
@login_required
def logout():
    """Log out the current user."""
    username = current_user.get_full_name()
    logout_user()
    flash(f'You have been logged out successfully, {username}. See you next time!', 'info')
    return redirect(url_for('auth.login'))

@auth_bp.route('/profile')
@login_required
def profile():
    """User profile page."""
    return render_template('auth/profile.html', user=current_user)

@auth_bp.route('/api/user-info')
@login_required
def user_info():
    """API endpoint to get current user information."""
    return jsonify({
        'success': True,
        'user': current_user.to_dict()
    })

# Error handlers for auth blueprint
@auth_bp.errorhandler(404)
def auth_not_found(e):
    """Handle 404 errors in auth blueprint."""
    return render_template('404.html'), 404

@auth_bp.errorhandler(500)
def auth_internal_error(e):
    """Handle 500 errors in auth blueprint."""
    db.session.rollback()
    return render_template('auth/login.html'), 500
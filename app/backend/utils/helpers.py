from functools import wraps
from flask import jsonify, request, current_app
import uuid
import re
import json

def validate_json_request(required_fields=None):
    """Decorator to validate JSON request data"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not request.is_json:
                return jsonify({'error': 'Request must be JSON'}), 400
            
            data = request.get_json()
            if not data:
                return jsonify({'error': 'No JSON data provided'}), 400
            
            if required_fields:
                missing_fields = [field for field in required_fields if field not in data]
                if missing_fields:
                    return jsonify({
                        'error': f'Missing required fields: {", ".join(missing_fields)}'
                    }), 400
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def validate_user_session(f):
    """Decorator to validate user session"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        session_id = request.headers.get('X-Session-ID')
        
        if not session_id:
            return jsonify({'error': 'Session ID header required'}), 401
        
        from ..models import User
        user = User.get_by_session_id(session_id)
        
        if not user:
            return jsonify({'error': 'Invalid session'}), 401
        
        # Add user to request context
        request.current_user = user
        
        return f(*args, **kwargs)
    return decorated_function

def generate_session_id():
    """Generate a unique session ID"""
    return str(uuid.uuid4())

def clean_movie_title(title):
    """Clean and normalize movie title"""
    if not title:
        return ""
    
    # Remove special characters and extra spaces
    cleaned = re.sub(r'[^\w\s-]', '', title)
    cleaned = re.sub(r'\s+', ' ', cleaned).strip()
    
    return cleaned

def format_runtime(minutes):
    """Format runtime from minutes to hours and minutes"""
    if not minutes or minutes <= 0:
        return "Unknown"
    
    hours = minutes // 60
    mins = minutes % 60
    
    if hours > 0:
        return f"{hours}h {mins}m"
    else:
        return f"{mins}m"

def truncate_text(text, max_length=200):
    """Truncate text to specified length with ellipsis"""
    if not text:
        return ""
    
    if len(text) <= max_length:
        return text
    
    return text[:max_length-3] + "..."

def calculate_popularity_score(vote_average, vote_count):
    """Calculate a popularity score based on rating and vote count"""
    if not vote_average or not vote_count:
        return 0
    
    # Weighted rating formula (similar to IMDB's weighted rating)
    # R = average rating, v = number of votes, m = minimum votes required, C = mean vote
    
    m = 50  # minimum votes required
    C = 6.0  # assume average movie rating
    R = vote_average
    v = vote_count
    
    # Weighted rating formula
    weighted_rating = (v / (v + m)) * R + (m / (v + m)) * C
    
    return round(weighted_rating, 2)

def safe_get(dictionary, key, default=None):
    """Safely get value from dictionary"""
    try:
        return dictionary.get(key, default) if dictionary else default
    except AttributeError:
        return default

def log_api_error(service_name, error_message, extra_data=None):
    """Log API errors with consistent format"""
    log_data = {
        'service': service_name,
        'error': str(error_message)
    }
    
    if extra_data:
        log_data.update(extra_data)
    
    current_app.logger.error(f"API Error: {json.dumps(log_data)}")

def validate_movie_ids(movie_ids):
    """Validate a list of movie IDs"""
    if not isinstance(movie_ids, list):
        return False, "Movie IDs must be a list"
    
    if len(movie_ids) != 10:
        return False, "Exactly 10 movie IDs are required"
    
    # Check if all are valid integers
    try:
        movie_ids = [int(mid) for mid in movie_ids]
    except (ValueError, TypeError):
        return False, "All movie IDs must be valid integers"
    
    # Check for duplicates
    if len(set(movie_ids)) != len(movie_ids):
        return False, "Duplicate movie IDs are not allowed"
    
    return True, movie_ids
"""
Main routes for Movie DJ application.
Handles home page and movie recommendation endpoints with hardcoded data.
"""
import os
import time
from flask import Blueprint, render_template, request, jsonify, current_app
from flask_login import login_required, current_user
from app.backend.utils.sample_data import load_sample_data
from app.backend.services.tmdb_service import get_tmdb_service
from app.backend.models import db, UserSelection, UserWatchedMovie, Recommendation
from .ai_recommendations import ai_recommendations_bp

# Create blueprint
main_bp = Blueprint('main', __name__)

# Global variables to store ML components (in production, use proper session management)
data_processor = None
ml_engine = None

# Initialize with sample data on first import
def initialize_data():
    global data_processor, ml_engine
    if data_processor is None or ml_engine is None:
        try:
            data_processor, ml_engine = load_sample_data()
            if data_processor is None or ml_engine is None:
                print("Warning: Failed to load sample data")
        except Exception as e:
            print(f"Error loading sample data: {e}")
            data_processor = None
            ml_engine = None

# Initialize data when module loads
try:
    initialize_data()
except Exception as e:
    print(f"Warning: Failed to initialize data on startup: {e}")
    data_processor = None
    ml_engine = None

# Removed file upload functionality - using hardcoded data

@main_bp.route('/')
@login_required
def index():
    """
    Home page route.
    Displays the main interface for getting movie recommendations.
    """
    # Ensure data is initialized
    initialize_data()
    return render_template('index.html', user=current_user)

@main_bp.route('/load-data', methods=['POST'])
def load_data():
    """
    Load sample movie data (replaces upload functionality).
    
    Returns:
        JSON response with data loading status
    """
    global data_processor, ml_engine
    
    try:
        # Load sample data
        data_processor, ml_engine = load_sample_data()
        
        if data_processor is None or ml_engine is None:
            return jsonify({
                'success': False,
                'message': 'Failed to load sample movie data'
            }), 500
        
        # Get data info for response
        data_info = data_processor.get_data_info()
        
        return jsonify({
            'success': True,
            'message': 'Sample movie dataset loaded successfully!',
            'data_info': {
                'total_movies': data_info['total_movies'],
                'columns': data_info['columns'],
                'sample_movies': data_info['sample_movies']
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'An error occurred: {str(e)}'
        }), 500

@main_bp.route('/recommend', methods=['POST'])
@login_required
def get_recommendations():
    """
    Get movie recommendations based on input movie title.
    
    Returns:
        JSON response with recommendations or error message
    """
    global ml_engine
    
    try:
        # Ensure data is initialized
        initialize_data()
        
        # Check if ML engine is initialized
        if ml_engine is None or not ml_engine.is_trained:
            return jsonify({
                'success': False,
                'message': 'Failed to initialize movie recommendation system'
            }), 500
        
        # Get request data
        data = request.get_json()
        if not data:
            return jsonify({
                'success': False,
                'message': 'No data provided'
            }), 400
        
        movie_title = data.get('movie_title', '').strip()
        num_recommendations = int(data.get('num_recommendations', 10))
        
        # Validate input
        if not movie_title:
            # If no movie title provided, return random recommendations
            result = ml_engine.get_random_recommendations(num_recommendations)
        else:
            # Get recommendations based on input movie
            result = ml_engine.get_recommendations(movie_title, num_recommendations)
        
        # Check if there was an error
        if 'error' in result:
            return jsonify({
                'success': False,
                'message': result['error'],
                'suggestions': result.get('suggestions', [])
            }), 400
        
        return jsonify({
            'success': True,
            'result': result
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'An error occurred: {str(e)}'
        }), 500

@main_bp.route('/movies', methods=['GET'])
@login_required
def get_movie_list():
    """
    Get list of all movies in the current dataset.
    Useful for autocomplete functionality.
    
    Returns:
        JSON response with list of movie titles
    """
    global data_processor
    
    try:
        if data_processor is None:
            return jsonify({
                'success': False,
                'message': 'No dataset loaded'
            }), 400
        
        movies = data_processor.get_movie_titles()
        
        return jsonify({
            'success': True,
            'movies': movies[:100]  # Limit to first 100 for performance
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'An error occurred: {str(e)}'
        }), 500

@main_bp.route('/status', methods=['GET'])
def get_status():
    """
    Get current application status (whether dataset is loaded, model is trained, etc.)
    
    Returns:
        JSON response with current status
    """
    global data_processor, ml_engine
    
    # Ensure data is initialized
    initialize_data()
    
    status = {
        'dataset_loaded': data_processor is not None,
        'model_trained': ml_engine is not None and ml_engine.is_trained,
        'total_movies': 0
    }
    
    if data_processor is not None:
        data_info = data_processor.get_data_info()
        if 'total_movies' in data_info:
            status['total_movies'] = data_info['total_movies']
    
    return jsonify({
        'success': True,
        'status': status
    })

@main_bp.route('/api/genres', methods=['GET'])
def get_genres_with_images():
    """Get all movie genres with representative images from TMDB"""
    try:
        current_app.logger.info("Starting genre fetch...")
        
        # Debug: Check if TMDB API key is configured
        tmdb_api_key = current_app.config.get('TMDB_API_KEY')
        current_app.logger.info(f"TMDB API key from config: {tmdb_api_key[:8] if tmdb_api_key else 'None'}...")
        
        tmdb_service = get_tmdb_service()
        current_app.logger.info("TMDB service initialized successfully")
        
        # Debug: Check if the service has the API key
        current_app.logger.info(f"TMDB service API key: {tmdb_service.api_key[:8] if tmdb_service.api_key else 'None'}...")
        
        if not tmdb_service.api_key:
            raise Exception("TMDB API key not configured")
            
        genre_data = tmdb_service.get_all_genre_images()
        current_app.logger.info(f"Fetched {len(genre_data)} genres")
        
        # Filter to common genres for better UX
        common_genres = [
            'action', 'comedy', 'drama', 'horror', 'romance', 
            'thriller', 'sci-fi', 'fantasy', 'adventure', 
            'animation', 'crime', 'documentary'
        ]
        
        filtered_genres = {}
        for genre_key in common_genres:
            if genre_key in genre_data:
                filtered_genres[genre_key] = genre_data[genre_key]
        
        # Add cache-busting timestamp to image URLs
        import time
        timestamp = int(time.time())
        for genre in filtered_genres.values():
            if genre.get('image_url'):
                # Add timestamp as query parameter to bust cache
                separator = '&' if '?' in genre['image_url'] else '?'
                genre['image_url'] = f"{genre['image_url']}{separator}_t={timestamp}"
        
        return jsonify({
            'success': True,
            'genres': filtered_genres,
            'timestamp': timestamp
        })
        
    except Exception as e:
        current_app.logger.error(f"Error fetching genres: {e}")
        # Fallback to static genres if TMDB fails
        fallback_genres = {
            'action': {'id': 28, 'name': 'Action', 'image_url': None, 'display_name': 'Action'},
            'comedy': {'id': 35, 'name': 'Comedy', 'image_url': None, 'display_name': 'Comedy'},
            'drama': {'id': 18, 'name': 'Drama', 'image_url': None, 'display_name': 'Drama'},
            'horror': {'id': 27, 'name': 'Horror', 'image_url': None, 'display_name': 'Horror'},
            'romance': {'id': 10749, 'name': 'Romance', 'image_url': None, 'display_name': 'Romance'},
            'thriller': {'id': 53, 'name': 'Thriller', 'image_url': None, 'display_name': 'Thriller'},
            'sci-fi': {'id': 878, 'name': 'Science Fiction', 'image_url': None, 'display_name': 'Sci-Fi'},
            'fantasy': {'id': 14, 'name': 'Fantasy', 'image_url': None, 'display_name': 'Fantasy'},
            'adventure': {'id': 12, 'name': 'Adventure', 'image_url': None, 'display_name': 'Adventure'},
            'animation': {'id': 16, 'name': 'Animation', 'image_url': None, 'display_name': 'Animation'},
            'crime': {'id': 80, 'name': 'Crime', 'image_url': None, 'display_name': 'Crime'},
            'documentary': {'id': 99, 'name': 'Documentary', 'image_url': None, 'display_name': 'Documentary'}
        }
        
        current_app.logger.info("Using fallback genres due to TMDB error")
        return jsonify({
            'success': True,
            'genres': fallback_genres,
            'fallback': True,
            'error_message': str(e)
        })

@main_bp.route('/search', methods=['GET', 'POST'])
@login_required
def search_movies():
    """
    Search for movies using TMDB API.
    
    GET: Display search form
    POST: Perform search and return results
    """
    if request.method == 'GET':
        return render_template('search.html', user=current_user)
    
    try:
        # Get search query from form
        query = request.form.get('query', '').strip()
        
        if not query:
            return jsonify({
                'success': False,
                'message': 'Please enter a search query'
            }), 400
        
        # Get TMDB service
        tmdb_service = get_tmdb_service()
        
        if not tmdb_service.api_key:
            return jsonify({
                'success': False,
                'message': 'TMDB API not configured'
            }), 500
        
        # Search for movies
        movies = tmdb_service.search_movies(query, limit=20)
        
        if not movies:
            return jsonify({
                'success': True,
                'message': f'No movies found for "{query}"',
                'movies': []
            })
        
        return jsonify({
            'success': True,
            'message': f'Found {len(movies)} movies for "{query}"',
            'movies': movies
        })
        
    except Exception as e:
        current_app.logger.error(f"Error searching movies: {e}")
        return jsonify({
            'success': False,
            'message': f'An error occurred while searching: {str(e)}'
        }), 500

@main_bp.route('/api/search', methods=['POST'])
@login_required
def api_search_movies():
    """
    API endpoint for movie search using TMDB API.
    
    Returns:
        JSON response with movie search results
    """
    try:
        # Get search query from JSON request
        data = request.get_json()
        if not data or 'query' not in data:
            return jsonify({
                'success': False,
                'message': 'Query parameter is required'
            }), 400
        
        query = data['query'].strip()
        
        if not query:
            return jsonify({
                'success': False,
                'message': 'Please enter a search query'
            }), 400
        
        # Get TMDB service
        tmdb_service = get_tmdb_service()
        
        if not tmdb_service.api_key:
            return jsonify({
                'success': False,
                'message': 'TMDB API not configured'
            }), 500
        
        # Search for movies
        movies = tmdb_service.search_movies(query, limit=20)
        
        if not movies:
            return jsonify({
                'success': True,
                'message': f'No movies found for "{query}"',
                'movies': []
            })
        
        return jsonify({
            'success': True,
            'message': f'Found {len(movies)} movies for "{query}"',
            'movies': movies
        })
        
    except Exception as e:
        current_app.logger.error(f"Error in API search: {e}")
        return jsonify({
            'success': False,
            'message': f'An error occurred while searching: {str(e)}'
        }), 500

@main_bp.route('/api/hero-slides')
def get_hero_slides():
    """Get hero slides for the carousel from TMDB popular movies."""
    try:
        tmdb_service = get_tmdb_service()
        if not tmdb_service:
            return jsonify({'success': False, 'error': 'TMDB service not available'}), 500
        
        # Get popular movies for hero slides
        slides = []
        
        # Fetch popular movies from different categories with randomization
        categories = [
            {'name': 'trending', 'endpoint': '/trending/movie/week'},
            {'name': 'popular', 'endpoint': '/movie/popular'},
            {'name': 'top_rated', 'endpoint': '/movie/top_rated'},
            {'name': 'now_playing', 'endpoint': '/movie/now_playing'},
            {'name': 'upcoming', 'endpoint': '/movie/upcoming'}
        ]
        
        import random
        
        for category in categories:
            try:
                # Randomize page number for variety
                page = random.randint(1, 3)
                response = tmdb_service._make_request(category['endpoint'], {'page': page})
                if response and 'results' in response:
                    # Shuffle results and take random movies
                    movies = response['results'].copy()
                    random.shuffle(movies)
                    
                    # Take up to 3 movies from each category
                    for movie in movies[:3]:
                        if movie.get('backdrop_path') and len(slides) < 12:
                            slide = {
                                'image': f"https://image.tmdb.org/t/p/original{movie['backdrop_path']}",
                                'title': movie.get('title', 'Amazing Cinema'),
                                'subtitle': movie.get('overview', 'Experience the magic of film')[:100] + '...' if movie.get('overview') else 'Experience the magic of film',
                                'movie_id': movie.get('id'),
                                'category': category['name'],
                                'rating': movie.get('vote_average', 0)
                            }
                            slides.append(slide)
                            
                            # Break if we have enough slides
                            if len(slides) >= 12:
                                break
                    
                    if len(slides) >= 12:
                        break
                        
            except Exception as e:
                print(f"Error fetching {category['name']} movies: {e}")
                continue
        
        # If we don't have enough slides, add some fallbacks
        while len(slides) < 12:
            fallback_slides = [
                {
                    'image': 'https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?ixlib=rb-4.0.3&auto=format&fit=crop&w=2070&q=80',
                    'title': 'Cinema Magic',
                    'subtitle': 'Where stories come to life',
                    'movie_id': None,
                    'category': 'fallback',
                    'rating': 0
                },
                {
                    'image': 'https://images.unsplash.com/photo-1517604931442-7e0c8ed2963c?ixlib=rb-4.0.3&auto=format&fit=crop&w=2070&q=80',
                    'title': 'Movie Night',
                    'subtitle': 'Unforgettable experiences await',
                    'movie_id': None,
                    'category': 'fallback',
                    'rating': 0
                },
                {
                    'image': 'https://images.unsplash.com/photo-1536440136628-849c177e76a1?ixlib=rb-4.0.3&auto=format&fit=crop&w=2070&q=80',
                    'title': 'Film Festival',
                    'subtitle': 'Celebrating the art of cinema',
                    'movie_id': None,
                    'category': 'fallback',
                    'rating': 0
                },
                {
                    'image': 'https://images.unsplash.com/photo-1574267432553-4b4628081c31?ixlib=rb-4.0.3&auto=format&fit=crop&w=2070&q=80',
                    'title': 'Classic Cinema',
                    'subtitle': 'Timeless stories that never fade',
                    'movie_id': None,
                    'category': 'fallback',
                    'rating': 0
                }
            ]
            slides.extend(fallback_slides[:12 - len(slides)])
        
        # Shuffle the final slides for more randomness
        random.shuffle(slides)
        
        return jsonify({
            'success': True,
            'slides': slides[:12],  # Return exactly 12 slides
            'timestamp': int(time.time())  # Add timestamp for cache busting
        })
        
    except Exception as e:
        print(f"Error in get_hero_slides: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@main_bp.route('/genre/<int:genre_id>')
def genre_recommendations(genre_id):
    """
    Get top 25 movies for a specific genre.
    
    Args:
        genre_id: TMDB genre ID
        
    Returns:
        Rendered template with genre movies
    """
    try:
        tmdb_service = get_tmdb_service()
        
        # Get genre information
        genres = tmdb_service.get_genres()
        if not genres:
            current_app.logger.error("Failed to fetch genres from TMDB")
            return render_template('404.html', error="Unable to fetch genre information"), 500
        
        genre_info = next((g for g in genres if g['id'] == genre_id), None)
        
        if not genre_info:
            current_app.logger.warning(f"Genre ID {genre_id} not found")
            return render_template('404.html', error="Genre not found"), 404
        
        # Get top 25 movies for this genre
        movies = tmdb_service.get_popular_movies_by_genre(genre_id, page=1, limit=25)
        
        # Handle case where no movies are found
        if not movies:
            current_app.logger.warning(f"No movies found for genre {genre_id} ({genre_info['name']})")
            # Return template with empty movies list - template will handle this gracefully
        
        # Get additional genre info for display
        try:
            genre_images = tmdb_service.get_all_genre_images()
            genre_key = genre_info['name'].lower().replace(' ', '-').replace('&', 'and').replace('science fiction', 'sci-fi')
            genre_image = genre_images.get(genre_key, {}).get('image_url')
        except Exception as e:
            current_app.logger.warning(f"Failed to fetch genre images: {e}")
            genre_image = None
        
        # Get user's watched movie IDs if user is authenticated
        watched_ids = []
        if current_user.is_authenticated:
            user_watched_movies = UserWatchedMovie.query.filter_by(user_id=current_user.id).all()
            watched_ids = [wm.movie_id for wm in user_watched_movies]
        
        return render_template('genre_recommendations.html', 
                             genre=genre_info,
                             movies=movies or [],
                             genre_image=genre_image,
                             user=current_user if current_user.is_authenticated else None,
                             watched_ids=watched_ids)
        
    except Exception as e:
        current_app.logger.error(f"Error fetching genre recommendations: {e}")
        return render_template('404.html', error="Failed to load genre recommendations"), 500











@main_bp.route('/mark_watched', methods=['POST'])
@login_required
def mark_watched():
    """
    Mark a movie as watched by the current user.
    
    Expected JSON payload:
    {
        "movie_id": int
    }
    
    Returns:
        JSON response with success/error status
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'status': 'error',
                'message': 'No data provided'
            }), 400
        
        movie_id = data.get('movie_id')
        
        # Validate required fields
        if not movie_id:
            return jsonify({
                'status': 'error',
                'message': 'movie_id is required'
            }), 400
        
        # Validate movie_id is integer
        try:
            movie_id = int(movie_id)
        except (ValueError, TypeError):
            return jsonify({
                'status': 'error',
                'message': 'movie_id must be an integer'
            }), 400
        
        # Check if already marked as watched
        existing_watch = UserWatchedMovie.query.filter_by(
            user_id=current_user.id,
            movie_id=movie_id
        ).first()
        
        if existing_watch:
            return jsonify({
                'status': 'success',
                'movie_id': movie_id,
                'message': 'Movie is already marked as watched'
            })
        
        # Get movie from TMDB to get tmdb_id
        tmdb_service = get_tmdb_service()
        movie_details = tmdb_service.get_movie_details(movie_id)
        
        if not movie_details:
            return jsonify({
                'status': 'error',
                'message': 'Movie not found in TMDB'
            }), 404
        
        # Create new watch record
        watched_movie = UserWatchedMovie(
            user_id=current_user.id,
            movie_id=movie_id,
            tmdb_id=movie_id  # TMDB ID is the same as movie_id in this case
        )
        
        db.session.add(watched_movie)
        db.session.commit()
        
        return jsonify({
            'status': 'success',
            'movie_id': movie_id
        })
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Error marking movie as watched: {str(e)}")
        
        # Handle unique constraint violations
        if 'UNIQUE constraint failed' in str(e):
            return jsonify({
                'status': 'success',
                'movie_id': movie_id,
                'message': 'Movie is already marked as watched'
            })
        
        return jsonify({
            'status': 'error',
            'message': 'An error occurred while marking movie as watched'
        }), 500

@main_bp.route('/unmark_watched', methods=['DELETE'])
@login_required
def unmark_watched():
    """
    Remove a movie from the user's watched list.
    
    Expected JSON payload:
    {
        "movie_id": int
    }
    
    Returns:
        JSON response with success/error status
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'status': 'error',
                'message': 'No data provided'
            }), 400
        
        movie_id = data.get('movie_id')
        
        # Validate required fields
        if not movie_id:
            return jsonify({
                'status': 'error',
                'message': 'movie_id is required'
            }), 400
        
        # Validate movie_id is integer
        try:
            movie_id = int(movie_id)
        except (ValueError, TypeError):
            return jsonify({
                'status': 'error',
                'message': 'movie_id must be an integer'
            }), 400
        
        # Find and delete the watch record
        watched_movie = UserWatchedMovie.query.filter_by(
            user_id=current_user.id,
            movie_id=movie_id
        ).first()
        
        if not watched_movie:
            return jsonify({
                'status': 'error',
                'message': 'Movie is not in your watched list'
            }), 404
        
        db.session.delete(watched_movie)
        db.session.commit()
        
        return jsonify({
            'status': 'removed',
            'movie_id': movie_id
        })
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Error unmarking movie as watched: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': 'An error occurred while removing movie from watched list'
        }), 500

@main_bp.route('/api/watched-movies')
@login_required
def get_watched_movies():
    """
    Get the current user's watched movies list.
    
    Query parameters:
    - page: int (default: 1)
    - per_page: int (default: 20, max: 100)
    - sort_by: string (default: 'watched_at', options: 'watched_at', 'title', 'rating')
    - sort_order: string (default: 'desc', options: 'asc', 'desc')
    
    Returns:
        JSON response with paginated list of watched movies
    """
    try:
        # Get query parameters
        page = request.args.get('page', 1, type=int)
        per_page = min(request.args.get('per_page', 20, type=int), 100)
        sort_by = request.args.get('sort_by', 'watched_at')
        sort_order = request.args.get('sort_order', 'desc')
        
        # Validate sort parameters
        valid_sort_fields = ['watched_at', 'title', 'rating']
        if sort_by not in valid_sort_fields:
            sort_by = 'watched_at'
        
        if sort_order not in ['asc', 'desc']:
            sort_order = 'desc'
        
        # Build query
        query = UserWatchedMovie.query.filter_by(user_id=current_user.id)
        
        # Add sorting
        if sort_by == 'title':
            query = query.join(UserWatchedMovie.movie).order_by(
                db.desc(Movie.title) if sort_order == 'desc' else Movie.title
            )
        elif sort_by == 'rating':
            query = query.order_by(
                db.desc(UserWatchedMovie.rating) if sort_order == 'desc' else UserWatchedMovie.rating
            )
        else:  # watched_at
            query = query.order_by(
                db.desc(UserWatchedMovie.watched_at) if sort_order == 'desc' else UserWatchedMovie.watched_at
            )
        
        # Paginate results
        pagination = query.paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )
        
        watched_movies = pagination.items
        
        return jsonify({
            'success': True,
            'watched_movies': [wm.to_dict() for wm in watched_movies],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': pagination.total,
                'pages': pagination.pages,
                'has_next': pagination.has_next,
                'has_prev': pagination.has_prev
            }
        })
        
    except Exception as e:
        current_app.logger.error(f"Error getting watched movies: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'An error occurred while retrieving watched movies'
        }), 500

@main_bp.route('/api/watched-status/<int:movie_id>')
@login_required
def get_watched_status(movie_id):
    """
    Check if a specific movie is watched by the current user.
    
    Args:
        movie_id: int - The movie ID to check
        
    Returns:
        JSON response with watched status and details
    """
    try:
        # Find the watch record
        watched_movie = UserWatchedMovie.query.filter_by(
            user_id=current_user.id,
            movie_id=movie_id
        ).first()
        
        if watched_movie:
            return jsonify({
                'success': True,
                'watched': True,
                'watched_at': watched_movie.watched_at.isoformat(),
                'rating': watched_movie.rating,
                'notes': watched_movie.notes
            })
        else:
            return jsonify({
                'success': True,
                'watched': False
            })
        
    except Exception as e:
        current_app.logger.error(f"Error checking watched status: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'An error occurred while checking watched status'
        }), 500

@main_bp.route('/watched-movies')
@login_required
def watched_movies_page():
    """
    Display the user's watched movies page.
    
    Returns:
        Rendered template with user's watched movies
    """
    try:
        # Get user's watched movies
        user_watched_movies = UserWatchedMovie.query.filter_by(
            user_id=current_user.id
        ).order_by(UserWatchedMovie.watched_at.desc()).all()
        
        # Get movie details from TMDB for each watched movie
        tmdb_service = get_tmdb_service()
        watched_movies_with_details = []
        
        for watched_movie in user_watched_movies:
            try:
                # Get movie details from TMDB
                movie_details = tmdb_service.get_movie_details(watched_movie.tmdb_id)
                
                if movie_details:
                    # Add watched info to movie details
                    movie_details['watched_at'] = watched_movie.watched_at
                    movie_details['rating'] = watched_movie.rating
                    movie_details['notes'] = watched_movie.notes
                    
                    # Debug logging
                    current_app.logger.info(f"Movie {watched_movie.tmdb_id}: poster_url = {movie_details.get('poster_url')}")
                    
                    watched_movies_with_details.append(movie_details)
                else:
                    # If TMDB doesn't have details, create basic info
                    basic_movie = {
                        'id': watched_movie.tmdb_id,
                        'title': f'Movie {watched_movie.tmdb_id}',
                        'overview': 'Movie details not available',
                        'poster_url': None,
                        'backdrop_url': None,
                        'release_date': None,
                        'vote_average': 0,
                        'vote_count': 0,
                        'watched_at': watched_movie.watched_at,
                        'rating': watched_movie.rating,
                        'notes': watched_movie.notes
                    }
                    watched_movies_with_details.append(basic_movie)
                    
            except Exception as e:
                current_app.logger.warning(f"Failed to fetch details for movie {watched_movie.tmdb_id}: {e}")
                continue
        
        # Get statistics
        total_watched = len(watched_movies_with_details)
        total_movies = len(user_watched_movies)
        
        return render_template('watched_movies.html',
                             watched_movies=watched_movies_with_details,
                             total_watched=total_watched,
                             user=current_user)
        
    except Exception as e:
        current_app.logger.error(f"Error loading watched movies page: {e}")
        return render_template('404.html', error="Failed to load watched movies"), 500



def generate_dj_narration(recommendations, watched_count):
    """
    Generate DJ-style narration for recommendations using OpenAI API
    
    Args:
        recommendations: List of recommended movies
        watched_count: Number of movies the user has watched
        
    Returns:
        String with DJ-style narration
    """
    try:
        # Check if OpenAI is available
        if not current_app.config.get('OPENAI_API_KEY'):
            return generate_fallback_narration(recommendations, watched_count)
        
        import openai
        
        # Create prompt for DJ-style narration
        movie_list = []
        for i, movie in enumerate(recommendations[:5], 1):  # Use top 5 for brevity
            movie_info = f"{i}. {movie.get('title', 'Unknown')} ({movie.get('release_date', 'Unknown')[:4] if movie.get('release_date') else 'Unknown'})"
            vote_avg = movie.get('vote_average')
            if vote_avg is not None and vote_avg > 0:
                movie_info += f" - {vote_avg}/10 stars"
            movie_list.append(movie_info)
        
        prompt = f"""You are a charismatic Movie DJ who creates personalized movie recommendations with witty, engaging commentary.

Based on a user who has watched {watched_count} movies, here are their top recommendations:

{chr(10).join(movie_list)}

Create a DJ-style narration that:
1. Addresses the user warmly and personally
2. Explains why these movies were chosen for them
3. Uses DJ/music terminology and metaphors
4. Is enthusiastic, fun, and engaging
5. Mentions their watching history if relevant
6. Keeps it under 200 words
7. Uses emojis sparingly but effectively

Make it sound like a real DJ introducing tracks on the radio!"""
        
        client = openai.OpenAI(api_key=current_app.config['OPENAI_API_KEY'])
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {
                    "role": "system",
                    "content": "You are a charismatic Movie DJ who creates personalized, witty movie recommendations using DJ/music terminology and metaphors."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            max_tokens=300,
            temperature=0.8
        )
        
        if response.choices and response.choices[0].message:
            return response.choices[0].message.content.strip()
        else:
            return generate_fallback_narration(recommendations, watched_count)
            
    except Exception as e:
        current_app.logger.warning(f"Failed to generate AI narration: {e}")
        return generate_fallback_narration(recommendations, watched_count)

def generate_fallback_narration(recommendations, watched_count):
    """Generate fallback narration when AI is unavailable"""
    
    if watched_count == 0:
        return """🎵 Welcome to Movie DJ, newcomer! 🎵

I'm your personal cinematic DJ, and I'm here to spin some amazing tracks (movies) just for you! Since you're just starting your movie journey, I've curated a selection of crowd-pleasers that'll get you hooked on the magic of cinema.

These picks are like the greatest hits of the movie world - they're the tracks that everyone knows and loves, perfect for building your movie taste! 🎬✨"""
    
    elif watched_count < 5:
        return f"""🎵 Hey there, movie explorer! 🎵

Your Movie DJ here, and I'm loving the vibe you're bringing with your {watched_count} movie adventures! I've been analyzing your taste and I've got some fresh tracks that I think will really hit the spot.

These recommendations are like discovering new artists that match your favorite genres - they've got that same energy and style that you've been vibing with! 🎬🎶"""
    
    else:
        return f"""🎵 What's up, movie connoisseur! 🎵

Your personal Movie DJ checking in! I've been studying your impressive collection of {watched_count} watched films, and let me tell you - you've got some serious taste! 

I've handpicked these recommendations like a DJ curating the perfect playlist. They're the hidden gems and crowd-pleasers that I know will resonate with your cinematic soul. Get ready for some serious movie magic! 🎬✨"""

@main_bp.route('/api/health/database')
def database_health_check():
    """
    Database health check endpoint.
    Returns information about database tables and connections.
    """
    try:
        from sqlalchemy import inspect
        
        # Get database inspector
        inspector = inspect(db.engine)
        
        # Get all table names
        tables = inspector.get_table_names()
        
        # Check critical tables
        critical_tables = ['users', 'movies', 'watched_movies', 'user_selections', 'recommendations']
        missing_tables = [table for table in critical_tables if table not in tables]
        
        # Get table info
        table_info = {}
        for table in tables:
            columns = inspector.get_columns(table)
            table_info[table] = {
                'column_count': len(columns),
                'columns': [col['name'] for col in columns]
            }
        
        health_status = {
            'success': True,
            'database_uri': str(db.engine.url).replace(db.engine.url.password, '***') if db.engine.url.password else str(db.engine.url),
            'total_tables': len(tables),
            'critical_tables_present': len(missing_tables) == 0,
            'missing_critical_tables': missing_tables,
            'tables': table_info,
            'message': 'Database is healthy' if len(missing_tables) == 0 else f'Missing critical tables: {missing_tables}'
        }
        
        status_code = 200 if len(missing_tables) == 0 else 500
        
        return jsonify(health_status), status_code
        
    except Exception as e:
        current_app.logger.error(f"Database health check failed: {e}")
        return jsonify({
            'success': False,
            'message': f'Database health check failed: {str(e)}',
            'error': str(e)
        }), 500

# Error handlers
@main_bp.errorhandler(413)
def too_large(e):
    """Handle file too large error."""
    return jsonify({
        'success': False,
        'message': 'File too large. Maximum size is 16MB.'
    }), 413

@main_bp.errorhandler(404)
def not_found(e):
    """Handle 404 errors."""
    return render_template('404.html'), 404

@main_bp.errorhandler(500)
def internal_error(e):
    """Handle 500 errors."""
    return jsonify({
        'success': False,
        'message': 'Internal server error occurred'
    }), 500
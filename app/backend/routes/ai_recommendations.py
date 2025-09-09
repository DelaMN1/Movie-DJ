from flask import Blueprint, jsonify, request, render_template, current_app
from flask_login import login_required, current_user
from ..database import db, Recommendation, UserWatchedMovie
from ..models import User
from ..services.ai_recommendation_service import ai_recommendation_service
from ..services.tmdb_service import get_tmdb_service

ai_recommendations_bp = Blueprint('ai_recommendations', __name__)

@ai_recommendations_bp.route('/generate-from-watched', methods=['POST'])
@login_required
def generate_recommendations_from_watched():
    """
    Generate AI recommendations based on user's watched movies
    
    POST data:
        - count: Number of recommendations to generate (default: 10)
    
    Returns:
        JSON response with AI-generated recommendations
    """
    try:
        data = request.get_json() or {}
        count = data.get('count', 10)
        
        # Limit count to reasonable range
        count = min(max(count, 1), 20)
        
        user_id = current_user.id
        
        # Generate AI recommendations
        result = ai_recommendation_service.generate_recommendations_from_watched(user_id, count)
        
        return jsonify(result)
        
    except Exception as e:
        current_app.logger.error(f"Error generating AI recommendations: {e}")
        return jsonify({
            'success': False,
            'message': 'Failed to generate recommendations. Please try again later.',
            'recommendations': []
        }), 500

@ai_recommendations_bp.route('/recommendations-page')
@login_required
def recommendations_page():
    """
    Display the AI recommendations page with user's personalized recommendations
    """
    try:
        user_id = current_user.id
        
        # Get user's recent recommendations
        recent_recommendations = Recommendation.query.filter_by(
            user_id=user_id
        ).order_by(Recommendation.shown_at.desc()).limit(20).all()
        
        # Get watched movies count for context
        watched_count = UserWatchedMovie.query.filter_by(user_id=user_id).count()
        
        return render_template('ai_recommendations.html', 
                             user=current_user,
                             recent_recommendations=recent_recommendations,
                             watched_count=watched_count)
        
    except Exception as e:
        current_app.logger.error(f"Error loading recommendations page: {e}")
        return render_template('ai_recommendations.html', 
                             user=current_user,
                             recent_recommendations=[],
                             watched_count=0)

@ai_recommendations_bp.route('/feedback', methods=['POST'])
@login_required
def record_feedback():
    """
    Record user feedback on a recommendation
    
    POST data:
        - recommendation_id: ID of the recommendation
        - action: 'like' or 'dislike'
    
    Returns:
        JSON response with success status
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'message': 'No data provided'
            }), 400
        
        recommendation_id = data.get('recommendation_id')
        action = data.get('action')
        
        if not recommendation_id or action not in ['like', 'dislike']:
            return jsonify({
                'success': False,
                'message': 'Invalid recommendation_id or action'
            }), 400
        
        user_id = current_user.id
        
        # Record feedback
        success = ai_recommendation_service.record_user_feedback(
            user_id, recommendation_id, action
        )
        
        if success:
            return jsonify({
                'success': True,
                'message': f'Thank you for your feedback! Your preference has been recorded.',
                'action': action
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Failed to record feedback. Please try again.'
            }), 500
        
    except Exception as e:
        current_app.logger.error(f"Error recording feedback: {e}")
        return jsonify({
            'success': False,
            'message': 'Failed to record feedback. Please try again later.'
        }), 500

@ai_recommendations_bp.route('/user-stats')
@login_required
def get_user_stats():
    """
    Get user's recommendation statistics and preferences
    
    Returns:
        JSON response with user stats
    """
    try:
        user_id = current_user.id
        
        # Get watched movies
        watched_movies = UserWatchedMovie.query.filter_by(user_id=user_id).all()
        
        # Get recommendations
        total_recommendations = Recommendation.query.filter_by(user_id=user_id).count()
        liked_recommendations = Recommendation.query.filter_by(
            user_id=user_id, action='like'
        ).count()
        disliked_recommendations = Recommendation.query.filter_by(
            user_id=user_id, action='dislike'
        ).count()
        
        # Calculate engagement rate
        engagement_rate = 0
        if total_recommendations > 0:
            engagement_rate = ((liked_recommendations + disliked_recommendations) / total_recommendations) * 100
        
        # Analyze preferences from watched movies
        tmdb_service = get_tmdb_service()
        genre_preferences = {}
        director_preferences = {}
        
        for watched in watched_movies[:20]:  # Analyze last 20 watched movies
            try:
                movie_details = tmdb_service.get_movie_details(watched.tmdb_id)
                if movie_details:
                    # Count genres
                    if movie_details.get('genre_ids'):
                        for genre_id in movie_details['genre_ids']:
                            genre_preferences[genre_id] = genre_preferences.get(genre_id, 0) + 1
                    
                    # Count directors
                    if movie_details.get('director'):
                        director_preferences[movie_details['director']] = director_preferences.get(movie_details['director'], 0) + 1
                        
            except Exception as e:
                current_app.logger.warning(f"Failed to analyze movie {watched.tmdb_id}: {e}")
        
        # Get top preferences
        top_genres = sorted(genre_preferences.items(), key=lambda x: x[1], reverse=True)[:5]
        top_directors = sorted(director_preferences.items(), key=lambda x: x[1], reverse=True)[:3]
        
        return jsonify({
            'success': True,
            'stats': {
                'total_watched': len(watched_movies),
                'total_recommendations': total_recommendations,
                'liked_recommendations': liked_recommendations,
                'disliked_recommendations': disliked_recommendations,
                'engagement_rate': round(engagement_rate, 1),
                'top_genres': [{'id': gid, 'count': count} for gid, count in top_genres],
                'top_directors': [{'name': name, 'count': count} for name, count in top_directors]
            }
        })
        
    except Exception as e:
        current_app.logger.error(f"Error getting user stats: {e}")
        return jsonify({
            'success': False,
            'message': 'Failed to retrieve user statistics.'
        }), 500 
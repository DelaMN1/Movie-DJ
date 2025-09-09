"""
TMDB-Only Recommendations Routes

This module provides routes for movie recommendations using only TMDB API,
completely bypassing any AI services. Fast, reliable, and free.
"""

from flask import Blueprint, jsonify, request, render_template, current_app
from flask_login import login_required, current_user
from ..services.tmdb_recommendation_service import tmdb_recommendation_service
from ..database import db, Recommendation
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

# Create blueprint
tmdb_recommendations_bp = Blueprint('tmdb_recommendations', __name__, url_prefix='/tmdb-recommendations')

@tmdb_recommendations_bp.route('/generate', methods=['POST'])
@login_required
def generate_recommendations():
    """
    Generate hybrid TMDB + OMDB movie recommendations
    
    Expected JSON payload:
    {
        "count": 20  // Optional, defaults to 20
    }
    """
    try:
        data = request.get_json() or {}
        count = data.get('count', 20)
        
        # Validate count
        if not isinstance(count, int) or count < 1 or count > 50:
            count = 20
        
        # Generate recommendations using enhanced TMDB service (now with OMDB)
        result = tmdb_recommendation_service.generate_recommendations(
            user_id=current_user.id,
            count=count
        )
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': result['message'],
                'recommendations': result['recommendations'],
                'based_on_count': result['based_on_count'],
                'source': 'TMDB',
                'generated_at': datetime.utcnow().isoformat()
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': result['message'],
                'source': 'TMDB'
            }), 500
            
    except Exception as e:
        logger.error(f"Error generating TMDB recommendations: {e}")
        return jsonify({
            'success': False,
            'message': 'Failed to generate recommendations. Please try again later.',
            'source': 'TMDB'
        }), 500

@tmdb_recommendations_bp.route('/recommendations-page')
@login_required
def recommendations_page():
    """Display TMDB recommendations page"""
    try:
        return render_template('tmdb_recommendations.html')
    except Exception as e:
        logger.error(f"Error rendering TMDB recommendations page: {e}")
        return render_template('error.html', error="Failed to load recommendations page"), 500

@tmdb_recommendations_bp.route('/user-stats')
@login_required
def get_user_stats():
    """Get user statistics for TMDB recommendations"""
    try:
        # Get user's recommendation statistics
        total_recommendations = Recommendation.query.filter_by(
            user_id=current_user.id,
            source='TMDB'
        ).count()
        
        liked_recommendations = Recommendation.query.filter_by(
            user_id=current_user.id,
            source='TMDB',
            action='like'
        ).count()
        
        disliked_recommendations = Recommendation.query.filter_by(
            user_id=current_user.id,
            source='TMDB',
            action='dislike'
        ).count()
        
        # Calculate engagement rate
        engagement_rate = 0
        if total_recommendations > 0:
            engagement_rate = ((liked_recommendations + disliked_recommendations) / total_recommendations) * 100
        
        # Get user's watched movies count
        from ..database import UserWatchedMovie
        total_watched = UserWatchedMovie.query.filter_by(user_id=current_user.id).count()
        
        return jsonify({
            'success': True,
            'stats': {
                'total_watched': total_watched,
                'total_recommendations': total_recommendations,
                'liked_recommendations': liked_recommendations,
                'disliked_recommendations': disliked_recommendations,
                'engagement_rate': round(engagement_rate, 1),
                'source': 'TMDB'
            }
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting user stats: {e}")
        return jsonify({
            'success': False,
            'message': 'Failed to get user statistics.',
            'source': 'TMDB'
        }), 500

@tmdb_recommendations_bp.route('/feedback', methods=['POST'])
@login_required
def record_feedback():
    """
    Record user feedback on a TMDB recommendation
    
    Expected JSON payload:
    {
        "recommendation_id": 123,
        "action": "like"  // or "dislike"
    }
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({
                'success': False,
                'message': 'No data provided.',
                'source': 'TMDB'
            }), 400
        
        recommendation_id = data.get('recommendation_id')
        action = data.get('action')
        
        # Validate inputs
        if not recommendation_id or not action:
            return jsonify({
                'success': False,
                'message': 'Missing recommendation_id or action.',
                'source': 'TMDB'
            }), 400
        
        if action not in ['like', 'dislike']:
            return jsonify({
                'success': False,
                'message': 'Action must be "like" or "dislike".',
                'source': 'TMDB'
            }), 400
        
        # Find and update the recommendation
        recommendation = Recommendation.query.filter_by(
            id=recommendation_id,
            user_id=current_user.id,
            source='TMDB'
        ).first()
        
        if not recommendation:
            return jsonify({
                'success': False,
                'message': 'Recommendation not found.',
                'source': 'TMDB'
            }), 404
        
        # Update the recommendation
        recommendation.action = action
        recommendation.feedback_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'Thank you for your feedback! You {action}d this recommendation.',
            'action': action,
            'source': 'TMDB'
        }), 200
        
    except Exception as e:
        logger.error(f"Error recording feedback: {e}")
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': 'Failed to record feedback. Please try again.',
            'source': 'TMDB'
        }), 500

@tmdb_recommendations_bp.route('/recent')
@login_required
def get_recent_recommendations():
    """Get user's recent TMDB recommendations"""
    try:
        # Get recent recommendations (last 20)
        recent_recommendations = Recommendation.query.filter_by(
            user_id=current_user.id,
            source='TMDB'
        ).order_by(Recommendation.created_at.desc()).limit(20).all()
        
        recommendations_data = []
        for rec in recent_recommendations:
            if rec.movie:
                rec_data = {
                    'id': rec.id,
                    'movie_id': rec.movie.id,
                    'tmdb_id': rec.tmdb_id,
                    'title': rec.movie.title,
                    'year': rec.movie.year,
                    'poster_url': rec.movie.poster_url,
                    'backdrop_url': rec.movie.backdrop_url,
                    'confidence_score': rec.confidence_score,
                    'commentary': rec.commentary,
                    'recommendation_reason': rec.recommendation_reason,
                    'action': rec.action,
                    'created_at': rec.created_at.isoformat() if rec.created_at else None,
                    'source': 'TMDB'
                }
                recommendations_data.append(rec_data)
        
        return jsonify({
            'success': True,
            'recommendations': recommendations_data,
            'count': len(recommendations_data),
            'source': 'TMDB'
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting recent recommendations: {e}")
        return jsonify({
            'success': False,
            'message': 'Failed to get recent recommendations.',
            'source': 'TMDB'
        }), 500

@tmdb_recommendations_bp.route('/clear', methods=['POST'])
@login_required
def clear_recommendations():
    """Clear all previous recommendations for the user"""
    try:
        # Clear previous recommendations
        deleted_count = tmdb_recommendation_service.clear_user_recommendations(current_user.id)
        
        return jsonify({
            'success': True,
            'message': f'Cleared {deleted_count} previous recommendations. You can now generate fresh recommendations!',
            'deleted_count': deleted_count,
            'source': 'TMDB'
        }), 200
        
    except Exception as e:
        logger.error(f"Error clearing recommendations: {e}")
        return jsonify({
            'success': False,
            'message': 'Failed to clear recommendations. Please try again.',
            'source': 'TMDB'
        }), 500

@tmdb_recommendations_bp.route('/health')
def health_check():
    """Health check for TMDB recommendations service"""
    try:
        # Test TMDB service
        if tmdb_recommendation_service.tmdb_service:
            # Try to get a single popular movie to test the service
            test_movies = tmdb_recommendation_service.tmdb_service.get_popular_movies(limit=1)
            
            if test_movies:
                return jsonify({
                    'success': True,
                    'message': 'TMDB recommendations service is healthy',
                    'source': 'TMDB',
                    'tmdb_connected': True,
                    'timestamp': datetime.utcnow().isoformat()
                }), 200
            else:
                return jsonify({
                    'success': False,
                    'message': 'TMDB service is not responding properly',
                    'source': 'TMDB',
                    'tmdb_connected': False,
                    'timestamp': datetime.utcnow().isoformat()
                }), 503
        else:
            return jsonify({
                'success': False,
                'message': 'TMDB service is not initialized',
                'source': 'TMDB',
                'tmdb_connected': False,
                'timestamp': datetime.utcnow().isoformat()
            }), 503
            
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return jsonify({
            'success': False,
            'message': f'Health check failed: {str(e)}',
            'source': 'TMDB',
            'tmdb_connected': False,
            'timestamp': datetime.utcnow().isoformat()
        }), 503 
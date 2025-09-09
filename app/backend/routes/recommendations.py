from flask import Blueprint, jsonify, request, current_app
from ..database import db, Movie, Recommendation
from ..models import User
from ..services.recommendation_engine import recommendation_engine
from ..services.ai_commentary import ai_commentary_service
from flask_login import login_required, current_user
from ..database import UserMovieSelection

recommendations_bp = Blueprint('recommendations', __name__)

@recommendations_bp.route('/generate', methods=['POST'])
def generate_recommendations():
    """Generate movie recommendations for a user"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        user_id = data.get('user_id')
        count = data.get('count', 1)
        
        if not user_id:
            return jsonify({'error': 'User ID is required'}), 400
        
        # Verify user exists
        user = User.query.get(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Generate recommendations
        recommended_movies = recommendation_engine.get_recommendations(user_id, count)
        
        if not recommended_movies:
            return jsonify({
                'recommendations': [],
                'message': 'No recommendations available at this time'
            }), 200
        
        # Generate AI commentary for each recommendation
        recommendations_with_commentary = []
        
        for movie in recommended_movies:
            # Generate AI commentary
            commentary = ai_commentary_service.generate_commentary(user_id, movie.id)
            
            # Save recommendation to database
            recommendation = Recommendation(
                user_id=user_id,
                movie_id=movie.id,
                ai_commentary=commentary
            )
            db.session.add(recommendation)
            
            recommendations_with_commentary.append({
                'id': recommendation.id,
                'movie': movie.to_dict(),
                'commentary': commentary
            })
        
        db.session.commit()
        
        return jsonify({
            'recommendations': recommendations_with_commentary,
            'count': len(recommendations_with_commentary)
        })
        
    except Exception as e:
        current_app.logger.error(f"Error generating recommendations: {e}")
        db.session.rollback()
        return jsonify({'error': 'Failed to generate recommendations'}), 500

@recommendations_bp.route('/feedback', methods=['POST'])
def record_feedback():
    """Record user feedback on recommendations"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        user_id = data.get('user_id')
        movie_id = data.get('movie_id')
        action = data.get('action')  # 'skip' or 'save'
        
        if not all([user_id, movie_id, action]):
            return jsonify({'error': 'user_id, movie_id, and action are required'}), 400
        
        if action not in ['skip', 'save']:
            return jsonify({'error': 'Action must be either "skip" or "save"'}), 400
        
        # Update recommendation feedback
        success = recommendation_engine.update_user_feedback(user_id, movie_id, action)
        
        if not success:
            return jsonify({'error': 'Recommendation not found'}), 404
        
        return jsonify({
            'message': 'Feedback recorded successfully',
            'action': action
        })
        
    except Exception as e:
        current_app.logger.error(f"Error recording feedback: {e}")
        return jsonify({'error': 'Failed to record feedback'}), 500

@recommendations_bp.route('/history/<int:user_id>')
def get_recommendation_history(user_id):
    """Get user's recommendation history"""
    try:
        # Verify user exists
        user = User.query.get(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Get recommendations with pagination
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        per_page = min(per_page, 50)  # Cap at 50
        
        recommendations = Recommendation.query.filter_by(user_id=user_id)\
            .order_by(Recommendation.shown_at.desc())\
            .paginate(page=page, per_page=per_page, error_out=False)
        
        return jsonify({
            'recommendations': [rec.to_dict() for rec in recommendations.items],
            'total': recommendations.total,
            'page': page,
            'per_page': per_page,
            'pages': recommendations.pages
        })
        
    except Exception as e:
        current_app.logger.error(f"Error fetching recommendation history: {e}")
        return jsonify({'error': 'Failed to fetch history'}), 500

@recommendations_bp.route('/profile/<int:user_id>')
def get_user_profile(user_id):
    """Get user's taste profile analysis"""
    try:
        # Verify user exists
        user = User.query.get(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Get taste profile
        profile = recommendation_engine.get_user_taste_profile(user_id)
        
        if not profile:
            return jsonify({'error': 'No profile data available'}), 404
        
        return jsonify({
            'user_id': user_id,
            'profile': profile
        })
        
    except Exception as e:
        current_app.logger.error(f"Error fetching user profile: {e}")
        return jsonify({'error': 'Failed to fetch profile'}), 500

@recommendations_bp.route('/stats/<int:user_id>')
def get_recommendation_stats(user_id):
    """Get recommendation statistics for a user"""
    try:
        # Verify user exists
        user = User.query.get(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Calculate stats
        total_recommendations = Recommendation.query.filter_by(user_id=user_id).count()
        skipped = Recommendation.query.filter_by(user_id=user_id, action='skip').count()
        saved = Recommendation.query.filter_by(user_id=user_id, action='save').count()
        
        skip_rate = (skipped / total_recommendations * 100) if total_recommendations > 0 else 0
        save_rate = (saved / total_recommendations * 100) if total_recommendations > 0 else 0
        
        return jsonify({
            'user_id': user_id,
            'total_recommendations': total_recommendations,
            'skipped': skipped,
            'saved': saved,
            'skip_rate': round(skip_rate, 1),
            'save_rate': round(save_rate, 1)
        })
        
    except Exception as e:
        current_app.logger.error(f"Error fetching recommendation stats: {e}")
        return jsonify({'error': 'Failed to fetch stats'}), 500

@recommendations_bp.route('/api/recommendations/from-selections', methods=['POST'])
@login_required
def get_recommendations_from_selections():
    """
    Get personalized movie recommendations based on user's selected top 10 movies.
    
    POST data:
        - count: Number of recommendations to return (default: 6)
    
    Returns:
        JSON response with movie recommendations and AI commentary
    """
    try:
        data = request.get_json() or {}
        count = data.get('count', 6)
        
        user_id = current_user.id
        
        # Get user's selected movies
        selected_movies = UserMovieSelection.query.filter_by(
            user_id=user_id,
            is_selected=True
        ).all()
        
        if not selected_movies:
            return jsonify({
                'success': False,
                'message': 'Please select some movies first to get personalized recommendations'
            }), 400
        
        # Get recommendation engine and AI commentary service
        # Use the imported singleton instances directly
        
        # Generate recommendations based on selected movies
        recommendations = recommendation_engine.get_recommendations_from_selections(
            selected_movies, 
            count=count
        )
        
        if not recommendations:
            return jsonify({
                'success': False,
                'message': 'Unable to generate recommendations at this time. Please try again later.'
            }), 500
        
        # Add AI commentary to each recommendation
        recommendations_with_commentary = []
        for rec in recommendations:
            try:
                # Generate AI commentary explaining why this movie was recommended
                commentary = ai_commentary.generate_recommendation_explanation(
                    selected_movies, 
                    rec
                )
                
                recommendations_with_commentary.append({
                    'movie': rec,
                    'commentary': commentary,
                    'confidence_score': rec.get('confidence_score', 0.0)
                })
            except Exception as e:
                # If AI commentary fails, use a fallback
                current_app.logger.warning(f"AI commentary failed for movie {rec.get('title', 'Unknown')}: {str(e)}")
                recommendations_with_commentary.append({
                    'movie': rec,
                    'commentary': f"Based on your taste in movies, we think you'll enjoy {rec.get('title', 'this film')}.",
                    'confidence_score': rec.get('confidence_score', 0.0)
                })
        
        # Sort by confidence score
        recommendations_with_commentary.sort(key=lambda x: x['confidence_score'], reverse=True)
        
        return jsonify({
            'success': True,
            'message': f'Generated {len(recommendations_with_commentary)} personalized recommendations for you!',
            'recommendations': recommendations_with_commentary,
            'based_on_count': len(selected_movies)
        })
        
    except Exception as e:
        current_app.logger.error(f"Error generating recommendations from selections: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'Failed to generate recommendations. Please try again later.'
        }), 500
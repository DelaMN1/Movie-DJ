"""
Hybrid TMDB + OMDB Movie Recommendation Service
"""

import logging
import random
import requests
from datetime import datetime
from flask import current_app
from ..database import db, Movie, UserWatchedMovie, Recommendation

logger = logging.getLogger(__name__)

class HybridRecommendationService:
    """Hybrid recommendation service using TMDB + OMDB APIs"""
    
    def __init__(self):
        self.tmdb_service = None
        self.omdb_api_key = None
        self._initialize_services()
    
    def _initialize_services(self):
        """Initialize TMDB and OMDB services"""
        try:
            from .tmdb_service import TMDBService
            self.tmdb_service = TMDBService()
            logger.info("TMDB service initialized successfully")
            
            self.omdb_api_key = current_app.config.get('OMDB_API_KEY') or current_app.config.get('OMDBAPI_KEY')
            if self.omdb_api_key:
                logger.info("OMDB API key found")
            else:
                logger.warning("No OMDB API key found - will use TMDB only")
                
        except Exception as e:
            logger.error(f"Failed to initialize services: {e}")
            self.tmdb_service = None
    
    def generate_recommendations(self, user_id, count=20):
        """Generate hybrid movie recommendations using TMDB + OMDB"""
        try:
            # Get user's watched movies
            watched_movies = self._get_user_watched_movies(user_id)
            
            # Get previously recommended movies to avoid duplicates
            previously_recommended = self._get_previously_recommended_movies(user_id)
            
            if not watched_movies:
                # If no watched movies, return hybrid popular movies
                return self._get_hybrid_popular_recommendations(count, previously_recommended)
            
            # Generate hybrid personalized recommendations
            recommendations = self._generate_hybrid_recommendations(watched_movies, count, previously_recommended)
            
            # Save recommendations to database
            saved_recommendations = self._save_recommendations(user_id, recommendations, "HYBRID")
            
            return {
                'success': True,
                'message': f'Generated {len(recommendations)} fresh hybrid recommendations based on your {len(watched_movies)} watched movies!',
                'recommendations': saved_recommendations,
                'based_on_count': len(watched_movies),
                'source': 'HYBRID'
            }
            
        except Exception as e:
            logger.error(f"Failed to generate hybrid recommendations: {e}")
            return {
                'success': False,
                'message': 'Failed to generate recommendations. Please try again later.',
                'recommendations': [],
                'source': 'HYBRID'
            }
    
    def _get_user_watched_movies(self, user_id):
        """Get user's watched movies with full details"""
        try:
            watched_movies = UserWatchedMovie.query.filter_by(user_id=user_id).all()
            
            movie_details = []
            for watched in watched_movies:
                if watched.movie:
                    movie_data = {
                        'id': watched.movie.id,
                        'tmdb_id': watched.movie.tmdb_id,
                        'title': watched.movie.title,
                        'genre_ids': watched.movie.genre_ids or [],
                        'release_date': watched.movie.year,
                        'rating': watched.rating or 3.5,
                        'director': watched.movie.director,
                        'plot': watched.movie.plot
                    }
                    movie_details.append(movie_data)
            
            return movie_details
            
        except Exception as e:
            logger.error(f"Failed to get watched movies: {e}")
            return []
    
    def _get_previously_recommended_movies(self, user_id):
        """Get list of previously recommended movie IDs to avoid duplicates"""
        try:
            previous_recommendations = Recommendation.query.filter_by(
                user_id=user_id,
                source='HYBRID'
            ).all()
            
            # Get TMDB IDs of previously recommended movies
            previously_recommended_ids = []
            for rec in previous_recommendations:
                if rec.tmdb_id:
                    previously_recommended_ids.append(rec.tmdb_id)
            
            return previously_recommended_ids
            
        except Exception as e:
            logger.error(f"Failed to get previously recommended movies: {e}")
            return []
    
    def clear_user_recommendations(self, user_id):
        """Clear all previous recommendations for a user"""
        try:
            deleted_count = Recommendation.query.filter_by(
                user_id=user_id,
                source='HYBRID'
            ).delete()
            
            db.session.commit()
            logger.info(f"Cleared {deleted_count} previous recommendations for user {user_id}")
            return deleted_count
            
        except Exception as e:
            logger.error(f"Failed to clear recommendations: {e}")
            db.session.rollback()
            return 0

# Singleton instance
hybrid_recommendation_service = HybridRecommendationService() 
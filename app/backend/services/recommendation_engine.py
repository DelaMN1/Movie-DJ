import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from ..database import db, Movie, UserSelection, Recommendation
from ..models import User
from flask import current_app
import random
from collections import Counter
from app.backend.services.tmdb_service import get_tmdb_service

class RecommendationEngine:
    """Movie recommendation engine using content-based filtering"""
    
    def __init__(self):
        self.genre_weight = 0.4
        self.director_weight = 0.25
        self.year_weight = 0.15
        self.rating_weight = 0.2
        self.tmdb_service = None
    
    def get_recommendations(self, user_id, num_recommendations=1):
        """Generate movie recommendations for a user"""
        try:
            # Get user's selected movies
            user_selections = UserSelection.query.filter_by(user_id=user_id).all()
            
            if not user_selections:
                current_app.logger.warning(f"No selections found for user {user_id}")
                return []
            
            selected_movies = [sel.movie for sel in user_selections]
            
            # Get movies user hasn't seen (not in selections or previous recommendations)
            excluded_movie_ids = self._get_excluded_movie_ids(user_id)
            
            # Find candidate movies
            candidate_movies = Movie.query.filter(
                ~Movie.id.in_(excluded_movie_ids)
            ).all()
            
            if not candidate_movies:
                current_app.logger.warning("No candidate movies available")
                return []
            
            # Calculate recommendations
            recommendations = self._calculate_recommendations(
                selected_movies, 
                candidate_movies, 
                num_recommendations
            )
            
            return recommendations
            
        except Exception as e:
            current_app.logger.error(f"Error generating recommendations: {e}")
            return []
    
    def get_recommendations_from_selections(self, selected_movies, count=6):
        """
        Generate personalized movie recommendations based on user's selected movies.
        
        Args:
            selected_movies: List of movie data dictionaries from TMDB
            count: Number of recommendations to return
        
        Returns:
            List of movie recommendation dictionaries with confidence scores
        """
        try:
            if not selected_movies:
                return []
            
            # Extract movie data from selections
            selected_titles = [movie.get('title', '') for movie in selected_movies]
            selected_genres = []
            for movie in selected_movies:
                if movie.get('genre_ids'):
                    selected_genres.extend(movie['genre_ids'])
            
            # Get unique genres and count frequency
            genre_frequency = {}
            for genre_id in selected_genres:
                genre_frequency[genre_id] = genre_frequency.get(genre_id, 0) + 1
            
            # Get TMDB service for fetching movies
            if not self.tmdb_service:
                self.tmdb_service = get_tmdb_service()
            
            # Strategy 1: Content-based filtering based on genres
            genre_recommendations = self._get_genre_based_recommendations(
                genre_frequency, 
                selected_titles, 
                count=count*2
            )
            
            # Strategy 2: Similar movie recommendations
            similar_recommendations = self._get_similar_movie_recommendations(
                selected_titles, 
                count=count*2
            )
            
            # Strategy 3: Popular movies in preferred genres
            popular_recommendations = self._get_popular_in_genres_recommendations(
                genre_frequency, 
                count=count
            )
            
            # Combine and score all recommendations
            all_recommendations = {}
            
            # Add genre-based recommendations
            for movie in genre_recommendations:
                movie_id = movie.get('id')
                if movie_id and movie_id not in all_recommendations:
                    score = self._calculate_genre_similarity_score(movie, genre_frequency)
                    all_recommendations[movie_id] = {
                        'movie': movie,
                        'score': score,
                        'source': 'genre_similarity'
                    }
            
            # Add similar movie recommendations
            for movie in similar_recommendations:
                movie_id = movie.get('id')
                if movie_id and movie_id not in all_recommendations:
                    score = self._calculate_similarity_score(movie, selected_movies)
                    all_recommendations[movie_id] = {
                        'movie': movie,
                        'score': score,
                        'source': 'similar_movies'
                    }
            
            # Add popular in genres recommendations
            for movie in popular_recommendations:
                movie_id = movie.get('id')
                if movie_id and movie_id not in all_recommendations:
                    score = self._calculate_popularity_score(movie, genre_frequency)
                    all_recommendations[movie_id] = {
                        'movie': movie,
                        'score': score,
                        'source': 'popular_in_genres'
                    }
            
            # Sort by score and return top recommendations
            sorted_recommendations = sorted(
                all_recommendations.values(), 
                key=lambda x: x['score'], 
                reverse=True
            )
            
            # Format final recommendations
            final_recommendations = []
            for rec in sorted_recommendations[:count]:
                movie_data = rec['movie'].copy()
                movie_data['confidence_score'] = min(rec['score'], 1.0)  # Normalize to 0-1
                movie_data['recommendation_source'] = rec['source']
                final_recommendations.append(movie_data)
            
            return final_recommendations
            
        except Exception as e:
            current_app.logger.error(f"Error generating recommendations from selections: {str(e)}")
            return []

    def _get_excluded_movie_ids(self, user_id):
        """Get IDs of movies to exclude from recommendations"""
        # Movies user has already selected
        selected_ids = db.session.query(UserSelection.movie_id).filter_by(user_id=user_id).all()
        selected_ids = [id[0] for id in selected_ids]
        
        # Movies user has already been shown (to avoid repeats)
        shown_ids = db.session.query(Recommendation.movie_id).filter_by(user_id=user_id).all()
        shown_ids = [id[0] for id in shown_ids]
        
        return list(set(selected_ids + shown_ids))
    
    def _calculate_recommendations(self, selected_movies, candidate_movies, num_recommendations):
        """Calculate similarity scores and return top recommendations"""
        movie_scores = []
        
        for candidate in candidate_movies:
            # Calculate similarity to all selected movies
            similarities = []
            
            for selected in selected_movies:
                similarity = self._calculate_movie_similarity(selected, candidate)
                similarities.append(similarity)
            
            # Use average similarity as final score
            avg_similarity = np.mean(similarities) if similarities else 0
            
            movie_scores.append({
                'movie': candidate,
                'score': avg_similarity
            })
        
        # Sort by score and return top recommendations
        movie_scores.sort(key=lambda x: x['score'], reverse=True)
        
        # Add some randomness to prevent always showing the same movies
        top_candidates = movie_scores[:num_recommendations * 3]  # Get 3x more than needed
        
        # Randomly select from top candidates
        recommendations = random.sample(
            top_candidates, 
            min(num_recommendations, len(top_candidates))
        )
        
        return [rec['movie'] for rec in recommendations]
    
    def _calculate_movie_similarity(self, movie_a, movie_b):
        """Calculate similarity between two movies"""
        total_score = 0
        
        # Genre similarity
        genre_score = self._calculate_genre_similarity(movie_a, movie_b)
        total_score += genre_score * self.genre_weight
        
        # Director similarity
        director_score = self._calculate_director_similarity(movie_a, movie_b)
        total_score += director_score * self.director_weight
        
        # Year similarity
        year_score = self._calculate_year_similarity(movie_a, movie_b)
        total_score += year_score * self.year_weight
        
        # Rating similarity
        rating_score = self._calculate_rating_similarity(movie_a, movie_b)
        total_score += rating_score * self.rating_weight
        
        return total_score
    
    def _calculate_genre_similarity(self, movie_a, movie_b):
        """Calculate genre similarity between two movies"""
        genres_a = set(movie_a.get_genre_ids())
        genres_b = set(movie_b.get_genre_ids())
        
        if not genres_a or not genres_b:
            return 0
        
        # Jaccard similarity
        intersection = len(genres_a.intersection(genres_b))
        union = len(genres_a.union(genres_b))
        
        return intersection / union if union > 0 else 0
    
    def _calculate_director_similarity(self, movie_a, movie_b):
        """Calculate director similarity"""
        if movie_a.director and movie_b.director:
            return 1.0 if movie_a.director.lower() == movie_b.director.lower() else 0.0
        return 0.0
    
    def _calculate_year_similarity(self, movie_a, movie_b):
        """Calculate year similarity (closer years = higher similarity)"""
        if not movie_a.year or not movie_b.year:
            return 0.0
        
        year_diff = abs(movie_a.year - movie_b.year)
        
        # Similarity decreases as year difference increases
        if year_diff == 0:
            return 1.0
        elif year_diff <= 5:
            return 0.8
        elif year_diff <= 10:
            return 0.6
        elif year_diff <= 20:
            return 0.3
        else:
            return 0.1
    
    def _calculate_rating_similarity(self, movie_a, movie_b):
        """Calculate rating similarity"""
        if not movie_a.rating or not movie_b.rating:
            return 0.0
        
        rating_diff = abs(movie_a.rating - movie_b.rating)
        
        # Normalize to 0-1 scale (ratings are 0-10)
        return max(0, 1 - (rating_diff / 10))
    
    def get_user_taste_profile(self, user_id):
        """Analyze user's taste based on their selections"""
        try:
            selections = UserSelection.query.filter_by(user_id=user_id).all()
            
            if not selections:
                return None
            
            movies = [sel.movie for sel in selections]
            
            # Analyze preferences
            genres = []
            directors = []
            years = []
            ratings = []
            
            for movie in movies:
                genres.extend(movie.get_genre_ids())
                if movie.director:
                    directors.append(movie.director)
                if movie.year:
                    years.append(movie.year)
                if movie.rating:
                    ratings.append(movie.rating)
            
            # Calculate preferences
            profile = {
                'favorite_genres': Counter(genres).most_common(3),
                'favorite_directors': Counter(directors).most_common(3),
                'avg_year': np.mean(years) if years else None,
                'year_range': (min(years), max(years)) if years else None,
                'avg_rating': np.mean(ratings) if ratings else None,
                'rating_range': (min(ratings), max(ratings)) if ratings else None
            }
            
            return profile
            
        except Exception as e:
            current_app.logger.error(f"Error analyzing user taste: {e}")
            return None
    
    def update_user_feedback(self, user_id, movie_id, action):
        """Update recommendation based on user feedback"""
        try:
            # Find the recommendation record
            recommendation = Recommendation.query.filter_by(
                user_id=user_id, 
                movie_id=movie_id
            ).first()
            
            if recommendation:
                recommendation.action = action
                db.session.commit()
                return True
            
            return False
            
        except Exception as e:
            current_app.logger.error(f"Error updating feedback: {e}")
            db.session.rollback()
            return False

    def _get_genre_based_recommendations(self, genre_frequency, selected_titles, count=12):
        """Get recommendations based on genre preferences."""
        try:
            # Get top genres by frequency
            top_genres = sorted(genre_frequency.items(), key=lambda x: x[1], reverse=True)[:3]
            
            recommendations = []
            for genre_id, frequency in top_genres:
                try:
                    # Get movies in this genre
                    genre_movies = self.tmdb_service.discover_movies(
                        with_genres=genre_id,
                        sort_by='popularity.desc',
                        page=1
                    )
                    
                    # Handle TMDB response format
                    if genre_movies and genre_movies.get('success') and 'results' in genre_movies:
                        # Filter out already selected movies
                        filtered_movies = [
                            movie for movie in genre_movies['results']
                            if movie.get('title') not in selected_titles
                        ]
                        recommendations.extend(filtered_movies[:count//len(top_genres)])
                        
                except Exception as e:
                    current_app.logger.warning(f"Error fetching genre {genre_id} movies: {str(e)}")
                    continue
            
            return recommendations
            
        except Exception as e:
            current_app.logger.error(f"Error in genre-based recommendations: {str(e)}")
            return []

    def _get_similar_movie_recommendations(self, selected_titles, count=12):
        """Get recommendations based on similar movies."""
        try:
            recommendations = []
            
            for title in selected_titles[:3]:  # Limit to avoid too many API calls
                try:
                    # Search for the movie to get its TMDB ID
                    search_results = self.tmdb_service.search_movies(title)
                    
                    # Handle TMDB response format
                    if search_results and search_results.get('success') and 'results' in search_results and search_results['results']:
                        movie_id = search_results['results'][0]['id']
                        
                        # Get similar movies
                        similar_movies = self.tmdb_service.get_similar_movies(movie_id)
                        if similar_movies and similar_movies.get('success') and 'results' in similar_movies:
                            # Filter out already selected movies
                            filtered_movies = [
                                movie for movie in similar_movies['results']
                                if movie.get('title') not in selected_titles
                            ]
                            recommendations.extend(filtered_movies[:count//3])
                        
                except Exception as e:
                    current_app.logger.warning(f"Error getting similar movies for {title}: {str(e)}")
                    continue
            
            return recommendations
            
        except Exception as e:
            current_app.logger.error(f"Error in similar movie recommendations: {str(e)}")
            return []

    def _get_popular_in_genres_recommendations(self, genre_frequency, count=6):
        """Get popular movies in user's preferred genres."""
        try:
            # Get top 2 genres
            top_genres = sorted(genre_frequency.items(), key=lambda x: x[1], reverse=True)[:2]
            
            recommendations = []
            for genre_id, frequency in top_genres:
                try:
                    # Get popular movies in this genre
                    popular_movies = self.tmdb_service.discover_movies(
                        with_genres=genre_id,
                        sort_by='popularity.desc',
                        page=1
                    )
                    
                    # Handle TMDB response format
                    if popular_movies and popular_movies.get('success') and 'results' in popular_movies:
                        recommendations.extend(popular_movies['results'][:count//len(top_genres)])
                        
                except Exception as e:
                    current_app.logger.warning(f"Error fetching popular movies for genre {genre_id}: {str(e)}")
                    continue
            
            return recommendations
            
        except Exception as e:
            current_app.logger.error(f"Error in popular in genres recommendations: {str(e)}")
            return []

    def _calculate_genre_similarity_score(self, movie, genre_frequency):
        """Calculate similarity score based on genre overlap."""
        try:
            if not movie.get('genre_ids') or not genre_frequency:
                return 0.0
            
            movie_genres = set(movie['genre_ids'])
            user_genres = set(genre_frequency.keys())
            
            # Calculate Jaccard similarity
            intersection = len(movie_genres.intersection(user_genres))
            union = len(movie_genres.union(user_genres))
            
            if union == 0:
                return 0.0
            
            base_score = intersection / union
            
            # Boost score based on genre frequency
            genre_boost = 0.0
            for genre_id in movie_genres.intersection(user_genres):
                genre_boost += genre_frequency[genre_id] * 0.1
            
            return min(base_score + genre_boost, 1.0)
            
        except Exception as e:
            current_app.logger.error(f"Error calculating genre similarity score: {str(e)}")
            return 0.0

    def _calculate_similarity_score(self, movie, selected_movies):
        """Calculate similarity score based on movie attributes."""
        try:
            if not selected_movies:
                return 0.0
            
            score = 0.0
            
            # Check genre overlap
            if movie.get('genre_ids'):
                movie_genres = set(movie['genre_ids'])
                for selected in selected_movies:
                    # Handle both database Movie objects and TMDB movie dictionaries
                    if hasattr(selected, 'genre_ids'):
                        # Database Movie object
                        selected_genres = set(selected.get_genre_ids())
                    elif isinstance(selected, dict) and selected.get('genre_ids'):
                        # TMDB movie dictionary
                        selected_genres = set(selected['genre_ids'])
                    else:
                        continue
                    
                    overlap = len(movie_genres.intersection(selected_genres))
                    if overlap > 0:
                        score += overlap * 0.2
            
            # Check year similarity (prefer movies from similar time periods)
            if movie.get('release_date'):
                movie_year = int(movie['release_date'][:4])
                for selected in selected_movies:
                    if hasattr(selected, 'year') and selected.year:
                        # Database Movie object
                        year_diff = abs(movie_year - int(selected.year))
                        if year_diff <= 5:
                            score += 0.3
                        elif year_diff <= 10:
                            score += 0.1
                    elif isinstance(selected, dict) and selected.get('release_date'):
                        # TMDB movie dictionary
                        selected_year = int(selected['release_date'][:4])
                        year_diff = abs(movie_year - selected_year)
                        if year_diff <= 5:
                            score += 0.3
                        elif year_diff <= 10:
                            score += 0.1
            
            # Normalize score
            return min(score, 1.0)
            
        except Exception as e:
            current_app.logger.error(f"Error calculating similarity score: {str(e)}")
            return 0.0

    def _calculate_popularity_score(self, movie, genre_frequency):
        """Calculate score based on popularity and genre preference."""
        try:
            score = 0.0
            
            # Base popularity score (normalized)
            if movie.get('popularity'):
                popularity = movie['popularity']
                # Normalize popularity (TMDB popularity is usually 0-1000+)
                normalized_popularity = min(popularity / 100.0, 1.0)
                score += normalized_popularity * 0.4
            
            # Rating score
            if movie.get('vote_average'):
                rating = movie['vote_average']
                normalized_rating = rating / 10.0
                score += normalized_rating * 0.3
            
            # Genre preference boost
            if movie.get('genre_ids') and genre_frequency:
                movie_genres = set(movie['genre_ids'])
                user_genres = set(genre_frequency.keys())
                genre_overlap = len(movie_genres.intersection(user_genres))
                if genre_overlap > 0:
                    score += genre_overlap * 0.1
            
            return min(score, 1.0)
            
        except Exception as e:
            current_app.logger.error(f"Error calculating popularity score: {str(e)}")
            return 0.0

# Singleton instance
recommendation_engine = RecommendationEngine()
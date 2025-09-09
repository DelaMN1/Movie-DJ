"""
TMDB-Only Movie Recommendation Service

This service provides movie recommendations using only TMDB API calls,
completely bypassing any AI services. It's fast, reliable, and free.
"""

import logging
from datetime import datetime
from flask import current_app
from ..database import db, Movie, UserWatchedMovie, Recommendation
from ..models import User
import random

logger = logging.getLogger(__name__)

class TMDBRecommendationService:
    """TMDB-only recommendation service - no AI, no paid APIs"""
    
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
            
            # OMDB API key will be checked when needed
            self.omdb_api_key = None
                
        except Exception as e:
            logger.error(f"Failed to initialize services: {e}")
            self.tmdb_service = None
    
    def _get_omdb_api_key(self):
        """Get OMDB API key from Flask config"""
        if self.omdb_api_key is None:
            try:
                from flask import current_app
                self.omdb_api_key = current_app.config.get('OMDB_API_KEY') or current_app.config.get('OMDBAPI_KEY')
                if self.omdb_api_key:
                    logger.info("OMDB API key found - hybrid mode enabled")
                else:
                    logger.info("No OMDB API key found - using TMDB only")
            except RuntimeError:
                logger.info("No application context - OMDB not available")
                self.omdb_api_key = None
        return self.omdb_api_key
    
    def generate_recommendations(self, user_id, count=20):
        """
        Generate movie recommendations using only TMDB data
        
        Args:
            user_id: User ID
            count: Number of recommendations to generate (default 20)
            
        Returns:
            dict with success status and recommendations
        """
        try:
            # Get user's watched movies
            watched_movies = self._get_user_watched_movies(user_id)
            
            # Get previously recommended movies to avoid duplicates
            previously_recommended = self._get_previously_recommended_movies(user_id)
            
            if not watched_movies:
                # If no watched movies, return popular movies
                return self._get_popular_recommendations(count, previously_recommended)
            
            # Generate personalized recommendations
            recommendations = self._generate_personalized_recommendations(watched_movies, count, previously_recommended)
            
            # Save recommendations to database
            saved_recommendations = self._save_recommendations(user_id, recommendations, "TMDB")
            
            return {
                'success': True,
                'message': f'Generated {len(recommendations)} fresh personalized recommendations based on your {len(watched_movies)} watched movies!',
                'recommendations': saved_recommendations,
                'based_on_count': len(watched_movies),
                'source': 'TMDB'
            }
            
        except Exception as e:
            logger.error(f"Failed to generate recommendations: {e}")
            return {
                'success': False,
                'message': 'Failed to generate recommendations. Please try again later.',
                'recommendations': [],
                'source': 'TMDB'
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
            from ..database import Recommendation
            previous_recommendations = Recommendation.query.filter_by(
                user_id=user_id,
                source='TMDB'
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
        """Clear all previous recommendations for a user (optional)"""
        try:
            from ..database import Recommendation
            deleted_count = Recommendation.query.filter_by(
                user_id=user_id,
                source='TMDB'
            ).delete()
            
            db.session.commit()
            logger.info(f"Cleared {deleted_count} previous recommendations for user {user_id}")
            return deleted_count
            
        except Exception as e:
            logger.error(f"Failed to clear recommendations: {e}")
            db.session.rollback()
            return 0
    
    def _generate_personalized_recommendations(self, watched_movies, count, exclude_ids=None):
        """Generate personalized recommendations based on user preferences"""
        try:
            # Analyze user preferences
            preferences = self._analyze_user_preferences(watched_movies)
            
            # Get watched movie IDs to exclude
            watched_tmdb_ids = [movie['tmdb_id'] for movie in watched_movies if movie.get('tmdb_id')]
            
            # Combine watched movies with previously recommended movies for exclusion
            all_exclude_ids = set(watched_tmdb_ids)
            if exclude_ids:
                all_exclude_ids.update(exclude_ids)
            
            recommendations = []
            
            # Strategy 1: Genre-based recommendations (60% of recommendations)
            genre_count = int(count * 0.6)
            if preferences['top_genres']:
                genre_recommendations = self._get_genre_recommendations(
                    preferences['top_genres'], 
                    list(all_exclude_ids), 
                    genre_count
                )
                recommendations.extend(genre_recommendations)
            
            # Strategy 2: Similar year range (20% of recommendations)
            year_count = int(count * 0.2)
            if preferences['year_range']:
                year_recommendations = self._get_year_recommendations(
                    preferences['year_range'],
                    list(all_exclude_ids),
                    year_count
                )
                recommendations.extend(year_recommendations)
            
            # Strategy 3: OMDB recommendations (20% of recommendations)
            omdb_count = int(count * 0.2)
            omdb_api_key = self._get_omdb_api_key()
            if omdb_api_key and omdb_count > 0:
                omdb_recommendations = self._get_omdb_recommendations(
                    preferences,
                    list(all_exclude_ids),
                    omdb_count
                )
                recommendations.extend(omdb_recommendations)
            
            # Strategy 4: Popular movies (remaining)
            popular_count = count - len(recommendations)
            if popular_count > 0:
                popular_recommendations = self._get_popular_recommendations(
                    popular_count, 
                    list(all_exclude_ids)
                )
                recommendations.extend(popular_recommendations)
            
            # Shuffle and return top recommendations
            random.shuffle(recommendations)
            return recommendations[:count]
            
        except Exception as e:
            logger.error(f"Failed to generate personalized recommendations: {e}")
            return self._get_popular_recommendations(count)
    
    def _analyze_user_preferences(self, watched_movies):
        """Analyze user preferences from watched movies"""
        preferences = {
            'genres': {},
            'years': [],
            'ratings': [],
            'top_genres': [],
            'year_range': None,
            'favorite_directors': {}
        }
        
        for movie in watched_movies:
            # Count genres
            if movie.get('genre_ids'):
                for genre_id in movie['genre_ids']:
                    preferences['genres'][genre_id] = preferences['genres'].get(genre_id, 0) + 1
            
            # Collect years
            if movie.get('release_date'):
                year = str(movie['release_date'])[:4]
                if year.isdigit():
                    preferences['years'].append(int(year))
            
            # Collect ratings
            if movie.get('rating'):
                preferences['ratings'].append(movie['rating'])
            
            # Collect directors
            if movie.get('director'):
                director = movie['director']
                preferences['favorite_directors'][director] = preferences['favorite_directors'].get(director, 0) + 1
        
        # Calculate top genres
        preferences['top_genres'] = sorted(
            preferences['genres'].items(), 
            key=lambda x: x[1], 
            reverse=True
        )[:3]
        
        # Calculate year range
        if preferences['years']:
            min_year = min(preferences['years'])
            max_year = max(preferences['years'])
            preferences['year_range'] = (min_year, max_year)
        
        return preferences
    
    def _get_genre_recommendations(self, top_genres, exclude_ids, count):
        """Get recommendations based on user's favorite genres"""
        recommendations = []
        
        for genre_id, genre_count in top_genres:
            if len(recommendations) >= count:
                break
            
            try:
                # Use TMDB discover API for genre-based recommendations
                genre_movies = self._discover_movies_by_genre(genre_id, exclude_ids, 10)
                
                for movie in genre_movies:
                    if len(recommendations) >= count:
                        break
                    
                    genre_name = self._get_genre_name(genre_id)
                    year = movie.get('release_date', '')[:4] if movie.get('release_date') else 'recent'
                    
                    movie['commentary'] = f"🎬 Your Movie DJ here! Since you love {genre_name} films, I'm spinning this {year} gem your way. It's got that same energy you enjoy!"
                    movie['confidence_score'] = 0.85
                    movie['tmdb_id'] = movie['id']
                    movie['recommendation_reason'] = f"Based on your {genre_name} preference"
                    
                    recommendations.append(movie)
                    
            except Exception as e:
                logger.warning(f"Failed to get genre recommendations for {genre_id}: {e}")
        
        return recommendations
    
    def _get_year_recommendations(self, year_range, exclude_ids, count):
        """Get recommendations from user's preferred year range"""
        try:
            min_year, max_year = year_range
            year_movies = self._discover_movies_by_year_range(min_year, max_year, exclude_ids, count)
            
            for movie in year_movies:
                year = movie.get('release_date', '')[:4] if movie.get('release_date') else 'recent'
                movie['commentary'] = f"⏰ Your Movie DJ with a blast from the past! This {year} classic fits perfectly with your taste in movies from that era!"
                movie['confidence_score'] = 0.8
                movie['tmdb_id'] = movie['id']
                movie['recommendation_reason'] = f"From your preferred era ({min_year}-{max_year})"
            
            return year_movies
            
        except Exception as e:
            logger.warning(f"Failed to get year recommendations: {e}")
            return []
    
    def _get_popular_recommendations(self, count, exclude_ids=None):
        """Get popular movie recommendations"""
        try:
            # Get more movies to account for exclusions
            popular_movies = self.tmdb_service.get_popular_movies(limit=count * 4)
            
            recommendations = []
            for movie in popular_movies:
                if len(recommendations) >= count:
                    break
                
                if exclude_ids and movie['id'] in exclude_ids:
                    continue
                
                year = movie.get('release_date', '')[:4] if movie.get('release_date') else 'recent'
                movie['commentary'] = f"🔥 Your Movie DJ dropping the hottest track! This {year} blockbuster is what everyone's talking about - perfect for your next movie night!"
                movie['confidence_score'] = 0.75
                movie['tmdb_id'] = movie['id']
                movie['recommendation_reason'] = "Popular and trending"
                
                recommendations.append(movie)
            
            return recommendations
            
        except Exception as e:
            logger.error(f"Failed to get popular recommendations: {e}")
            return []
    
    def _get_omdb_recommendations(self, preferences, exclude_ids, count):
        """Get OMDB-based recommendations"""
        try:
            import requests
            recommendations = []
            
            # Get OMDB API key
            api_key = self._get_omdb_api_key()
            if not api_key:
                logger.warning("No OMDB API key available")
                return []
            
            # Strategy 1: Search by favorite directors
            if preferences.get('favorite_directors'):
                top_directors = sorted(
                    preferences['favorite_directors'].items(),
                    key=lambda x: x[1],
                    reverse=True
                )[:2]
                
                for director, director_count in top_directors:
                    if len(recommendations) >= count:
                        break
                    
                    director_movies = self._search_omdb_by_director(director, exclude_ids, 5, api_key)
                    recommendations.extend(director_movies)
            
            # Strategy 2: Search by genre keywords
            if preferences['top_genres'] and len(recommendations) < count:
                genre_keywords = self._get_genre_keywords(preferences['top_genres'])
                for keyword in genre_keywords:
                    if len(recommendations) >= count:
                        break
                    
                    keyword_movies = self._search_omdb_by_keyword(keyword, exclude_ids, 3, api_key)
                    recommendations.extend(keyword_movies)
            
            # Add OMDB-specific metadata
            for movie in recommendations:
                movie['commentary'] = f"🎵 Your Movie DJ with an OMDB exclusive! This {movie.get('year', 'classic')} film comes from our expanded database!"
                movie['confidence_score'] = 0.8
                movie['recommendation_reason'] = f"OMDB: Based on your preferences"
                movie['source'] = 'OMDB'
            
            return recommendations[:count]
            
        except Exception as e:
            logger.error(f"Failed to get OMDB recommendations: {e}")
            return []
    
    def _search_omdb_by_director(self, director, exclude_ids, limit, api_key):
        """Search OMDB for movies by director"""
        try:
            import requests
            movies = []
            search_url = f"http://www.omdbapi.com/?apikey={api_key}&s={director}&type=movie"
            
            response = requests.get(search_url, timeout=10)
            data = response.json()
            
            if data.get('Response') == 'True' and data.get('Search'):
                for item in data['Search'][:limit]:
                    # Get detailed movie info
                    detail_url = f"http://www.omdbapi.com/?apikey={api_key}&i={item['imdbID']}&plot=short"
                    detail_response = requests.get(detail_url, timeout=10)
                    detail_data = detail_response.json()
                    
                    if detail_data.get('Response') == 'True':
                        movie = self._format_omdb_movie(detail_data)
                        if movie and movie.get('title') not in [m.get('title') for m in movies]:
                            movies.append(movie)
            
            return movies
            
        except Exception as e:
            logger.warning(f"Failed to search OMDB by director {director}: {e}")
            return []
    
    def _search_omdb_by_keyword(self, keyword, exclude_ids, limit, api_key):
        """Search OMDB for movies by keyword"""
        try:
            import requests
            movies = []
            search_url = f"http://www.omdbapi.com/?apikey={api_key}&s={keyword}&type=movie"
            
            response = requests.get(search_url, timeout=10)
            data = response.json()
            
            if data.get('Response') == 'True' and data.get('Search'):
                for item in data['Search'][:limit]:
                    # Get detailed movie info
                    detail_url = f"http://www.omdbapi.com/?apikey={api_key}&i={item['imdbID']}&plot=short"
                    detail_response = requests.get(detail_url, timeout=10)
                    detail_data = detail_response.json()
                    
                    if detail_data.get('Response') == 'True':
                        movie = self._format_omdb_movie(detail_data)
                        if movie and movie.get('title') not in [m.get('title') for m in movies]:
                            movies.append(movie)
            
            return movies
            
        except Exception as e:
            logger.warning(f"Failed to search OMDB by keyword {keyword}: {e}")
            return []
    
    def _format_omdb_movie(self, omdb_data):
        """Format OMDB movie data"""
        try:
            return {
                'id': omdb_data.get('imdbID'),
                'title': omdb_data.get('Title', 'Unknown'),
                'overview': omdb_data.get('Plot', ''),
                'release_date': omdb_data.get('Year', ''),
                'vote_average': float(omdb_data.get('imdbRating', 0)) if omdb_data.get('imdbRating') != 'N/A' else 0,
                'vote_count': int(omdb_data.get('imdbVotes', '0').replace(',', '')) if omdb_data.get('imdbVotes') != 'N/A' else 0,
                'poster_url': omdb_data.get('Poster') if omdb_data.get('Poster') != 'N/A' else None,
                'backdrop_url': None,  # OMDB doesn't provide backdrop
                'genre_ids': [],
                'director': omdb_data.get('Director', ''),
                'year': omdb_data.get('Year', ''),
                'tmdb_id': None,  # OMDB movies don't have TMDB IDs
                'source': 'OMDB'
            }
        except Exception as e:
            logger.warning(f"Failed to format OMDB movie: {e}")
            return None
    
    def _get_genre_keywords(self, top_genres):
        """Get search keywords for genres"""
        genre_keywords = {
            28: ["action", "adventure", "thriller"],
            12: ["adventure", "fantasy", "quest"],
            16: ["animation", "animated", "cartoon"],
            35: ["comedy", "funny", "humor"],
            80: ["crime", "detective", "mystery"],
            99: ["documentary", "real", "true story"],
            18: ["drama", "emotional", "serious"],
            10751: ["family", "kids", "children"],
            14: ["fantasy", "magic", "supernatural"],
            36: ["history", "historical", "period"],
            27: ["horror", "scary", "frightening"],
            10402: ["music", "musical", "concert"],
            9648: ["mystery", "suspense", "thriller"],
            10749: ["romance", "love", "romantic"],
            878: ["sci-fi", "science fiction", "futuristic"],
            53: ["thriller", "suspense", "tension"],
            10752: ["war", "military", "battle"],
            37: ["western", "cowboy", "frontier"]
        }
        
        keywords = []
        for genre_id, _ in top_genres:
            if genre_id in genre_keywords:
                keywords.extend(genre_keywords[genre_id][:2])  # Take first 2 keywords per genre
        
        return keywords[:6]  # Return max 6 keywords
    
    def _discover_movies_by_genre(self, genre_id, exclude_ids, limit):
        """Discover movies by genre using TMDB API"""
        try:
            params = {
                'with_genres': genre_id,
                'sort_by': 'popularity.desc',
                'include_adult': False,
                'include_video': False,
                'page': 1,
                'language': 'en-US'
            }
            
            response = self.tmdb_service._make_request('/discover/movie', params)
            
            if response and 'results' in response:
                movies = []
                for movie in response['results']:
                    if len(movies) >= limit:
                        break
                    
                    if exclude_ids and movie['id'] in exclude_ids:
                        continue
                    
                    formatted_movie = self._format_movie_data(movie)
                    movies.append(formatted_movie)
                
                return movies
            
            return []
            
        except Exception as e:
            logger.warning(f"Failed to discover movies for genre {genre_id}: {e}")
            return []
    
    def _discover_movies_by_year_range(self, min_year, max_year, exclude_ids, limit):
        """Discover movies from a specific year range"""
        try:
            params = {
                'primary_release_date.gte': f"{min_year}-01-01",
                'primary_release_date.lte': f"{max_year}-12-31",
                'sort_by': 'popularity.desc',
                'include_adult': False,
                'include_video': False,
                'page': 1,
                'language': 'en-US'
            }
            
            response = self.tmdb_service._make_request('/discover/movie', params)
            
            if response and 'results' in response:
                movies = []
                for movie in response['results']:
                    if len(movies) >= limit:
                        break
                    
                    if exclude_ids and movie['id'] in exclude_ids:
                        continue
                    
                    formatted_movie = self._format_movie_data(movie)
                    movies.append(formatted_movie)
                
                return movies
            
            return []
            
        except Exception as e:
            logger.warning(f"Failed to discover movies for year range: {e}")
            return []
    
    def _format_movie_data(self, movie):
        """Format movie data from TMDB API"""
        return {
            'id': movie['id'],
            'title': movie.get('title', 'Unknown'),
            'overview': movie.get('overview', ''),
            'release_date': movie.get('release_date', ''),
            'vote_average': movie.get('vote_average', 0),
            'vote_count': movie.get('vote_count', 0),
            'popularity': movie.get('popularity', 0),
            'poster_path': movie.get('poster_path'),
            'backdrop_path': movie.get('backdrop_path'),
            'genre_ids': movie.get('genre_ids', []),
            'poster_url': f"https://image.tmdb.org/t/p/w500{movie.get('poster_path')}" if movie.get('poster_path') else None,
            'backdrop_url': f"https://image.tmdb.org/t/p/original{movie.get('backdrop_path')}" if movie.get('backdrop_path') else None
        }
    
    def _get_genre_name(self, genre_id):
        """Get genre name from ID"""
        genre_map = {
            28: "Action", 12: "Adventure", 16: "Animation", 35: "Comedy",
            80: "Crime", 99: "Documentary", 18: "Drama", 10751: "Family",
            14: "Fantasy", 36: "History", 27: "Horror", 10402: "Music",
            9648: "Mystery", 10749: "Romance", 878: "Science Fiction",
            10770: "TV Movie", 53: "Thriller", 10752: "War", 37: "Western"
        }
        return genre_map.get(genre_id, f"Genre {genre_id}")
    
    def _save_recommendations(self, user_id, recommendations, source):
        """Save recommendations to database"""
        try:
            saved_recommendations = []
            
            for rec in recommendations:
                try:
                    # Find or create local movie
                    local_movie = Movie.query.filter_by(tmdb_id=rec['tmdb_id']).first()
                    
                    if not local_movie:
                        local_movie = Movie(
                            tmdb_id=rec['tmdb_id'],
                            title=rec.get('title', 'Unknown'),
                            year=rec.get('release_date', '')[:4] if rec.get('release_date') else None,
                            director=rec.get('director'),
                            poster_url=rec.get('poster_url'),
                            backdrop_url=rec.get('backdrop_url'),
                            rating=rec.get('vote_average'),
                            vote_count=rec.get('vote_count'),
                            plot=rec.get('overview'),
                            genre_ids=rec.get('genre_ids', [])
                        )
                        db.session.add(local_movie)
                        db.session.flush()  # Get the ID
                    
                    # Create recommendation record
                    recommendation = Recommendation(
                        user_id=user_id,
                        movie_id=local_movie.id,
                        tmdb_id=rec['tmdb_id'],
                        source=source,
                        confidence_score=rec.get('confidence_score', 0.7),
                        commentary=rec.get('commentary', ''),
                        recommendation_reason=rec.get('recommendation_reason', ''),
                        created_at=datetime.utcnow()
                    )
                    
                    db.session.add(recommendation)
                    db.session.flush()  # Get the ID
                    
                    # Add to saved recommendations
                    saved_rec = {
                        'id': recommendation.id,
                        'movie_id': local_movie.id,
                        'tmdb_id': rec['tmdb_id'],
                        'title': rec.get('title', 'Unknown'),
                        'overview': rec.get('overview', ''),
                        'release_date': rec.get('release_date', ''),
                        'vote_average': rec.get('vote_average', 0),
                        'vote_count': rec.get('vote_count', 0),
                        'poster_url': rec.get('poster_url'),
                        'backdrop_url': rec.get('backdrop_url'),
                        'genre_ids': rec.get('genre_ids', []),
                        'confidence_score': rec.get('confidence_score', 0.7),
                        'commentary': rec.get('commentary', ''),
                        'recommendation_reason': rec.get('recommendation_reason', ''),
                        'source': source
                    }
                    
                    saved_recommendations.append(saved_rec)
                    
                except Exception as e:
                    logger.warning(f"Failed to save recommendation {rec.get('tmdb_id')}: {e}")
                    continue
            
            db.session.commit()
            logger.info(f"Saved {len(saved_recommendations)} recommendations to database")
            return saved_recommendations
            
        except Exception as e:
            logger.error(f"Failed to save recommendations: {e}")
            db.session.rollback()
            return []

# Singleton instance
tmdb_recommendation_service = TMDBRecommendationService() 
import openai
import google.generativeai as genai
from flask import current_app
from ..database import db, Movie, UserWatchedMovie, Recommendation
from ..models import User
import json
from datetime import datetime
import random
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class AIRecommendationService:
    """Enhanced AI service for generating recommendations from watched movies with complete fallback system"""
    
    def __init__(self):
        self.openai_client = None
        self.gemini_client = None
        self.tmdb_service = None
        self.ml_model = None
        self.preferred_ai = 'openai'  # Default to OpenAI, can be 'openai' or 'gemini'
        
        # Initialize ML model immediately
        self._initialize_ml_model()
    
    def _initialize_openai_client(self):
        """Initialize OpenAI client with API test"""
        try:
            if not current_app:
                return False
            
            api_key = current_app.config.get('OPENAI_API_KEY')
            if api_key:
                self.openai_client = openai.OpenAI(api_key=api_key)
                
                # Test the API connection with a simple call
                try:
                    response = self.openai_client.chat.completions.create(
                        model="gpt-3.5-turbo",
                        messages=[{"role": "user", "content": "Hello"}],
                        max_tokens=5
                    )
                    current_app.logger.info("OpenAI client initialized and tested successfully")
                    return True
                except Exception as test_error:
                    current_app.logger.error(f"OpenAI API test failed: {test_error}")
                    self.openai_client = None
                    return False
            else:
                current_app.logger.warning("OpenAI API key not configured")
                return False
        except Exception as e:
            if current_app:
                current_app.logger.error(f"Failed to initialize OpenAI client: {e}")
            self.openai_client = None
            return False
    
    def _initialize_gemini_client(self):
        """Initialize Gemini client with API test"""
        try:
            if not current_app:
                return False
            
            if genai is None:
                current_app.logger.warning("Google Generative AI module not available")
                return False
            
            api_key = current_app.config.get('GEMINI_API_KEY')
            if api_key:
                genai.configure(api_key=api_key)
                
                # Try different model names - the correct one is 'gemini-1.5-pro'
                try:
                    self.gemini_client = genai.GenerativeModel('gemini-1.5-pro')
                    # Test the API connection with a simple call
                    response = self.gemini_client.generate_content("Hello")
                    current_app.logger.info("Gemini client initialized with gemini-1.5-pro successfully")
                    return True
                except Exception as test_error:
                    current_app.logger.warning(f"gemini-1.5-pro failed, trying gemini-pro: {test_error}")
                    try:
                        self.gemini_client = genai.GenerativeModel('gemini-pro')
                        response = self.gemini_client.generate_content("Hello")
                        current_app.logger.info("Gemini client initialized with gemini-pro successfully")
                        return True
                    except Exception as test_error2:
                        current_app.logger.error(f"Both Gemini models failed: {test_error2}")
                        self.gemini_client = None
                        return False
            else:
                current_app.logger.warning("Gemini API key not configured")
                return False
        except Exception as e:
            if current_app:
                current_app.logger.error(f"Failed to initialize Gemini client: {e}")
            self.gemini_client = None
            return False
    
    def _initialize_ml_model(self):
        """Initialize custom ML model for recommendations"""
        try:
            # Enhanced ML model with user preference learning
            self.ml_model = {
                'vectorizer': TfidfVectorizer(stop_words='english', max_features=1000),
                'movies_data': [],
                'user_preferences': {},
                'fitted': False,
                'genre_weights': {},
                'director_weights': {},
                'actor_weights': {},
                'year_preferences': [],
                'rating_preferences': []
            }
            current_app.logger.info("Enhanced ML model initialized successfully")
            return True
        except Exception as e:
            if current_app:
                current_app.logger.error(f"Failed to initialize ML model: {e}")
            self.ml_model = None
            return False
    
    def _get_tmdb_service(self):
        """Get TMDB service instance"""
        if not self.tmdb_service:
            from .tmdb_service import get_tmdb_service
            self.tmdb_service = get_tmdb_service()
        return self.tmdb_service
    
    def generate_recommendations_from_watched(self, user_id, count=10):
        """
        Generate AI-powered recommendations based on user's watched movies
        Uses complete fallback system: OpenAI → Gemini → Custom ML → TMDB
        
        Args:
            user_id: User ID
            count: Number of recommendations to generate
            
        Returns:
            List of recommendation dictionaries with AI commentary
        """
        try:
            # Get user's watched movies
            watched_movies = UserWatchedMovie.query.filter_by(user_id=user_id).all()
            
            if not watched_movies:
                return {
                    'success': False,
                    'message': 'No watched movies found. Please watch some movies first to get personalized recommendations.',
                    'recommendations': []
                }
            
            # Get movie details from TMDB
            tmdb_service = self._get_tmdb_service()
            watched_movie_details = []
            
            for watched in watched_movies:
                try:
                    movie_details = tmdb_service.get_movie_details(watched.tmdb_id)
                    if movie_details:
                        movie_details['watched_at'] = watched.watched_at
                        movie_details['rating'] = watched.rating
                        watched_movie_details.append(movie_details)
                except Exception as e:
                    current_app.logger.warning(f"Failed to get details for movie {watched.tmdb_id}: {e}")
            
            if not watched_movie_details:
                return {
                    'success': False,
                    'message': 'Unable to retrieve watched movie details.',
                    'recommendations': []
                }
            
            # Step 1: Try OpenAI API
            current_app.logger.info("Step 1: Attempting OpenAI API recommendations...")
            recommendations = self._try_openai_recommendations(watched_movie_details, count)
            if recommendations:
                current_app.logger.info("OpenAI recommendations generated successfully")
                return self._save_and_return_recommendations(user_id, recommendations, "OpenAI")
            
            # Step 2: Try Gemini API
            current_app.logger.info("Step 2: OpenAI failed, attempting Gemini API...")
            recommendations = self._try_gemini_recommendations(watched_movie_details, count)
            if recommendations:
                current_app.logger.info("Gemini recommendations generated successfully")
                return self._save_and_return_recommendations(user_id, recommendations, "Gemini")
            
            # Step 3: Try Custom ML Model
            current_app.logger.info("Step 3: Gemini failed, attempting Custom ML Model...")
            recommendations = self._try_ml_recommendations(watched_movie_details, count)
            if recommendations:
                current_app.logger.info("ML model recommendations generated successfully")
                return self._save_and_return_recommendations(user_id, recommendations, "Custom ML")
            
            # Step 4: Use TMDB Fallback
            current_app.logger.info("Step 4: All AI services failed, using TMDB fallback...")
            recommendations = self._generate_tmdb_fallback_recommendations(watched_movie_details, count)
            return self._save_and_return_recommendations(user_id, recommendations, "TMDB Fallback")
            
        except Exception as e:
            current_app.logger.error(f"Error generating recommendations: {e}")
            return {
                'success': False,
                'message': 'Failed to generate recommendations. Please try again later.',
                'recommendations': []
            }
    
    def _try_openai_recommendations(self, watched_movies, count):
        """Step 1: Try OpenAI API for recommendations"""
        try:
            if not self.openai_client:
                if not self._initialize_openai_client():
                    return None
            
            # Create prompt for AI
            prompt = self._create_recommendation_prompt(watched_movies, count)
            
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {
                        "role": "system",
                        "content": """You are an expert movie recommendation AI. Based on a user's watched movies, suggest new movies they would enjoy. 
                        Return ONLY a JSON array of movie recommendations with the following structure:
                        [
                            {
                                "title": "Movie Title",
                                "tmdb_id": 12345,
                                "commentary": "Personalized explanation of why this movie was recommended",
                                "confidence_score": 0.85
                            }
                        ]
                        
                        Rules:
                        - Use real TMDB movie IDs
                        - Provide specific, personalized commentary
                        - Confidence scores should be between 0.1 and 1.0
                        - Focus on movies released after 1990
                        - Consider genre preferences, directors, actors, themes
                        - Be specific about connections to their watched movies"""
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=2000,
                temperature=0.7
            )
            
            if response.choices and response.choices[0].message:
                content = response.choices[0].message.content.strip()
                
                # Parse JSON response
                try:
                    recommendations = json.loads(content)
                    
                    # Validate and enhance recommendations
                    enhanced_recommendations = []
                    for rec in recommendations[:count]:
                        if self._validate_recommendation(rec):
                            # Get additional details from TMDB
                            enhanced_rec = self._enhance_recommendation_with_tmdb(rec)
                            if enhanced_rec:
                                enhanced_recommendations.append(enhanced_rec)
                    
                    return enhanced_recommendations
                    
                except json.JSONDecodeError as e:
                    current_app.logger.error(f"Failed to parse OpenAI response: {e}")
                    return None
            
            return None
            
        except Exception as e:
            current_app.logger.error(f"OpenAI recommendation generation failed: {e}")
            return None
    
    def _try_gemini_recommendations(self, watched_movies, count):
        """Step 2: Try Gemini API for recommendations"""
        try:
            if not self.gemini_client:
                if not self._initialize_gemini_client():
                    return None
            
            # Create prompt for AI
            prompt = self._create_recommendation_prompt(watched_movies, count)
            
            response = self.gemini_client.generate_content(
                f"""You are an expert movie recommendation AI. Based on a user's watched movies, suggest new movies they would enjoy.

{prompt}

Return ONLY a JSON array of movie recommendations with the following structure:
[
    {{
        "title": "Movie Title",
        "tmdb_id": 12345,
        "commentary": "Personalized explanation of why this movie was recommended",
        "confidence_score": 0.85
    }}
]"""
            )
            
            if response and response.text:
                content = response.text.strip()
                
                # Parse JSON response
                try:
                    recommendations = json.loads(content)
                    
                    # Validate and enhance recommendations
                    enhanced_recommendations = []
                    for rec in recommendations[:count]:
                        if self._validate_recommendation(rec):
                            # Get additional details from TMDB
                            enhanced_rec = self._enhance_recommendation_with_tmdb(rec)
                            if enhanced_rec:
                                enhanced_recommendations.append(enhanced_rec)
                    
                    return enhanced_recommendations
                    
                except json.JSONDecodeError as e:
                    current_app.logger.error(f"Failed to parse Gemini response: {e}")
                    return None
            
            return None
            
        except Exception as e:
            current_app.logger.error(f"Gemini recommendation generation failed: {e}")
            return None
    
    def _try_ml_recommendations(self, watched_movies, count):
        """Step 3: Try Custom ML Model for recommendations"""
        try:
            if not self.ml_model:
                if not self._initialize_ml_model():
                    return None
            
            # Prepare data for ML model
            movie_texts = []
            movie_ids = []
            
            for movie in watched_movies:
                # Create text representation of movie
                text = f"{movie.get('title', '')} {movie.get('plot', '')} {movie.get('director', '')}"
                if movie.get('cast'):
                    text += f" {' '.join(movie['cast'])}"
                movie_texts.append(text)
                movie_ids.append(movie.get('tmdb_id'))
            
            if not movie_texts:
                return None
            
            # Fit TF-IDF vectorizer
            try:
                tfidf_matrix = self.ml_model['vectorizer'].fit_transform(movie_texts)
                self.ml_model['fitted'] = True
            except Exception as e:
                current_app.logger.error(f"Failed to fit ML model: {e}")
                return None
            
            # Train the ML model on user preferences
            self._train_ml_model(watched_movies)
            
            # Get user preferences
            user_preferences = self._extract_user_preferences(watched_movies)
            
            # Get candidate movies from TMDB
            tmdb_service = self._get_tmdb_service()
            candidate_movies = self._get_candidate_movies(tmdb_service, user_preferences, count * 3)
            
            if not candidate_movies:
                return None
            
            # Score and rank candidates
            scored_movies = []
            for movie in candidate_movies:
                score = self._calculate_ml_score(movie, user_preferences, watched_movies)
                if score > 0:
                    movie['confidence_score'] = min(score, 0.9)  # Cap at 0.9 for ML
                    movie['commentary'] = self._generate_ml_commentary(movie, user_preferences)
                    scored_movies.append(movie)
            
            # Sort by score and return top recommendations
            scored_movies.sort(key=lambda x: x['confidence_score'], reverse=True)
            return scored_movies[:count]
            
        except Exception as e:
            current_app.logger.error(f"ML recommendation generation failed: {e}")
            return None
    
    def _train_ml_model(self, watched_movies):
        """Train the ML model on user's watched movies and preferences"""
        try:
            if not self.ml_model:
                return
            
            # Extract and store user preferences
            preferences = self._extract_user_preferences(watched_movies)
            
            # Update model weights based on user preferences
            self.ml_model['user_preferences'] = preferences
            
            # Calculate genre weights (normalized by total movies)
            total_movies = len(watched_movies)
            if total_movies > 0:
                for genre_id, count in preferences['genres'].items():
                    self.ml_model['genre_weights'][genre_id] = count / total_movies
            
            # Calculate director weights
            for director, count in preferences['directors'].items():
                self.ml_model['director_weights'][director] = count / total_movies
            
            # Calculate actor weights
            for actor, count in preferences['actors'].items():
                self.ml_model['actor_weights'][actor] = count / total_movies
            
            # Store year and rating preferences
            self.ml_model['year_preferences'] = preferences['years']
            self.ml_model['rating_preferences'] = preferences['ratings']
            
            current_app.logger.info(f"ML model trained on {len(watched_movies)} movies with {len(preferences['genres'])} genres, {len(preferences['directors'])} directors, {len(preferences['actors'])} actors")
            
        except Exception as e:
            current_app.logger.error(f"Failed to train ML model: {e}")
    
    def _extract_user_preferences(self, watched_movies):
        """Extract user preferences from watched movies"""
        preferences = {
            'genres': {},
            'directors': {},
            'actors': {},
            'years': [],
            'ratings': []
        }
        
        for movie in watched_movies:
            # Count genres
            if movie.get('genre_ids'):
                for genre_id in movie['genre_ids']:
                    preferences['genres'][genre_id] = preferences['genres'].get(genre_id, 0) + 1
            
            # Count directors
            if movie.get('director'):
                preferences['directors'][movie['director']] = preferences['directors'].get(movie['director'], 0) + 1
            
            # Count actors
            if movie.get('cast'):
                for actor in movie['cast'][:3]:  # Top 3 actors
                    preferences['actors'][actor] = preferences['actors'].get(actor, 0) + 1
            
            # Collect years
            if movie.get('release_date'):
                year = movie['release_date'][:4]
                if year.isdigit():
                    preferences['years'].append(int(year))
            
            # Collect ratings
            if movie.get('rating'):
                preferences['ratings'].append(movie['rating'])
        
        return preferences
    
    def _get_candidate_movies(self, tmdb_service, preferences, limit=30):
        """Get candidate movies from TMDB based on user preferences"""
        candidates = []
        
        # Get movies from top genres
        top_genres = sorted(preferences['genres'].items(), key=lambda x: x[1], reverse=True)[:3]
        
        for genre_id, count in top_genres:
            try:
                genre_movies = tmdb_service.get_popular_movies_by_genre(genre_id, limit=limit//len(top_genres))
                candidates.extend(genre_movies)
            except Exception as e:
                current_app.logger.warning(f"Failed to get movies for genre {genre_id}: {e}")
        
        # If we don't have enough, add popular movies
        if len(candidates) < limit:
            try:
                popular_movies = tmdb_service.get_popular_movies(limit=limit - len(candidates))
                candidates.extend(popular_movies)
            except Exception as e:
                current_app.logger.warning(f"Failed to get popular movies: {e}")
        
        return candidates[:limit]
    
    def _calculate_ml_score(self, movie, preferences, watched_movies):
        """Calculate ML-based recommendation score using trained weights"""
        score = 0.0
        
        # Use trained genre weights if available
        if self.ml_model and self.ml_model.get('genre_weights'):
            if movie.get('genre_ids'):
                for genre_id in movie['genre_ids']:
                    if genre_id in self.ml_model['genre_weights']:
                        score += self.ml_model['genre_weights'][genre_id] * 0.4
        else:
            # Fallback to basic genre matching
            if movie.get('genre_ids'):
                for genre_id in movie['genre_ids']:
                    if genre_id in preferences['genres']:
                        score += preferences['genres'][genre_id] * 0.3
        
        # Director match using trained weights
        if self.ml_model and self.ml_model.get('director_weights'):
            if movie.get('director') and movie['director'] in self.ml_model['director_weights']:
                score += self.ml_model['director_weights'][movie['director']] * 0.5
        else:
            if movie.get('director') and movie['director'] in preferences['directors']:
                score += preferences['directors'][movie['director']] * 0.4
        
        # Actor match using trained weights
        if self.ml_model and self.ml_model.get('actor_weights'):
            if movie.get('cast'):
                for actor in movie['cast'][:3]:
                    if actor in self.ml_model['actor_weights']:
                        score += self.ml_model['actor_weights'][actor] * 0.3
        else:
            if movie.get('cast'):
                for actor in movie['cast'][:3]:
                    if actor in preferences['actors']:
                        score += preferences['actors'][actor] * 0.2
        
        # Year preference using trained preferences
        if self.ml_model and self.ml_model.get('year_preferences'):
            if movie.get('release_date'):
                try:
                    movie_year = int(movie['release_date'][:4])
                    avg_user_year = sum(self.ml_model['year_preferences']) / len(self.ml_model['year_preferences'])
                    year_diff = abs(movie_year - avg_user_year)
                    if year_diff <= 5:
                        score += 0.25
                    elif year_diff <= 10:
                        score += 0.15
                except (ValueError, TypeError):
                    pass
        elif movie.get('release_date') and preferences['years']:
            try:
                movie_year = int(movie['release_date'][:4])
                avg_user_year = sum(preferences['years']) / len(preferences['years'])
                year_diff = abs(movie_year - avg_user_year)
                if year_diff <= 5:
                    score += 0.2
                elif year_diff <= 10:
                    score += 0.1
            except (ValueError, TypeError):
                pass
        
        # Rating preference using trained preferences
        vote_average = movie.get('vote_average')
        if vote_average is not None:
            try:
                vote_average = float(vote_average)
                if self.ml_model and self.ml_model.get('rating_preferences'):
                    avg_user_rating = sum(self.ml_model['rating_preferences']) / len(self.ml_model['rating_preferences'])
                    if vote_average >= avg_user_rating:
                        score += 0.2
                elif preferences['ratings']:
                    avg_user_rating = sum(preferences['ratings']) / len(preferences['ratings'])
                    if vote_average >= avg_user_rating:
                        score += 0.1
            except (ValueError, TypeError):
                pass
        
        # Normalize score
        return min(score / 10, 0.9)  # Cap at 0.9
    
    def _generate_ml_commentary(self, movie, preferences):
        """Generate commentary for ML-based recommendation"""
        commentary_parts = []
        
        # Genre-based commentary
        if movie.get('genre_ids'):
            top_genre = max(preferences['genres'].items(), key=lambda x: x[1])[0] if preferences['genres'] else None
            if top_genre and top_genre in movie['genre_ids']:
                genre_name = self._get_genre_name(top_genre)
                commentary_parts.append(f"Based on your love for {genre_name} films")
        
        # Director-based commentary
        if movie.get('director') and movie['director'] in preferences['directors']:
            commentary_parts.append(f"from your favorite director {movie['director']}")
        
        # Actor-based commentary
        if movie.get('cast'):
            for actor in movie['cast'][:2]:
                if actor in preferences['actors']:
                    commentary_parts.append(f"starring {actor}")
                    break
        
        if commentary_parts:
            return f"🎬 Your Movie DJ's ML algorithm picked this gem! {' '.join(commentary_parts)} - it's a perfect match for your taste!"
        else:
            return f"🎬 Your Movie DJ's smart algorithm found this {movie.get('release_date', '')[:4] if movie.get('release_date') else 'amazing'} film that matches your viewing patterns!"
    
    def _generate_tmdb_fallback_recommendations(self, watched_movies, count):
        """Step 4: Generate TMDB fallback recommendations"""
        try:
            current_app.logger.info("Using TMDB discover API fallback for recommendations")
            
            # Analyze user preferences
            genre_counts = {}
            year_range = []
            rating_preference = 0
            
            for movie in watched_movies:
                # Handle different movie object types
                movie_data = {}
                if isinstance(movie, dict):
                    movie_data = movie
                elif hasattr(movie, '__dict__'):
                    movie_data = movie.__dict__
                elif hasattr(movie, 'movie') and movie.movie:
                    movie_data = {
                        'genre_ids': getattr(movie.movie, 'genre_ids', []),
                        'release_date': getattr(movie.movie, 'release_date', ''),
                        'rating': getattr(movie.movie, 'rating', 0)
                    }
                
                # Count genres
                if movie_data.get('genre_ids'):
                    for genre_id in movie_data['genre_ids']:
                        genre_counts[genre_id] = genre_counts.get(genre_id, 0) + 1
                
                # Collect years for range calculation
                if movie_data.get('release_date'):
                    year = movie_data['release_date'][:4]
                    if year.isdigit():
                        year_range.append(int(year))
                
                # Calculate average rating preference
                if movie_data.get('rating'):
                    rating_preference += movie_data['rating']
            
            # Calculate preferences
            top_genres = sorted(genre_counts.items(), key=lambda x: x[1], reverse=True)[:3]
            avg_rating = rating_preference / len(watched_movies) if watched_movies else 7.0
            
            # Get watched movie IDs to exclude
            watched_tmdb_ids = []
            for w in watched_movies:
                if hasattr(w, 'tmdb_id'):
                    watched_tmdb_ids.append(w.tmdb_id)
                elif isinstance(w, dict) and 'tmdb_id' in w:
                    watched_tmdb_ids.append(w['tmdb_id'])
                elif hasattr(w, 'movie') and w.movie and w.movie.tmdb_id:
                    watched_tmdb_ids.append(w.movie.tmdb_id)
            
            # Use TMDB discover API for smart recommendations
            tmdb_service = self._get_tmdb_service()
            recommendations = []
            
            # Strategy 1: Discover movies in user's top genres
            for genre_id, genre_count in top_genres:
                if len(recommendations) >= count:
                    break
                    
                try:
                    # Use discover API with genre filter
                    discover_movies = self._discover_movies_by_genre(tmdb_service, genre_id, watched_tmdb_ids, 3)
                    for movie in discover_movies:
                        if len(recommendations) >= count:
                            break
                        
                        year = movie.get('release_date', '')[:4] if movie.get('release_date') else 'recent'
                        genre_name = self._get_genre_name(genre_id)
                        movie['commentary'] = f"🎬 Your Movie DJ here! Since you're vibing with {genre_name} films, I'm spinning this {year} gem your way. It's got that same energy you love!"
                        movie['confidence_score'] = 0.8
                        movie['tmdb_id'] = movie['id']
                        recommendations.append(movie)
                        
                except Exception as e:
                    current_app.logger.warning(f"Failed to discover movies for genre {genre_id}: {e}")
            
            # Strategy 2: If we need more, get popular movies with similar rating preferences
            if len(recommendations) < count:
                try:
                    popular_movies = tmdb_service.get_popular_movies(limit=20)
                    for movie in popular_movies:
                        if len(recommendations) >= count:
                            break
                        
                        if movie['id'] not in watched_tmdb_ids:
                            year = movie.get('release_date', '')[:4] if movie.get('release_date') else 'recent'
                            movie['commentary'] = f"🔥 Your Movie DJ dropping the hottest track! This {year} blockbuster is what everyone's talking about - perfect for your next movie night!"
                            movie['confidence_score'] = 0.7
                            movie['tmdb_id'] = movie['id']
                            recommendations.append(movie)
                            
                except Exception as e:
                    current_app.logger.warning(f"Failed to get popular movies: {e}")
            
            # Strategy 3: Top rated movies as final fallback
            if len(recommendations) < count:
                try:
                    top_rated_movies = tmdb_service.get_top_rated_movies(limit=10)
                    for movie in top_rated_movies:
                        if len(recommendations) >= count:
                            break
                        
                        if movie['id'] not in watched_tmdb_ids:
                            year = movie.get('release_date', '')[:4] if movie.get('release_date') else 'recent'
                            rating = movie.get('vote_average')
                            # Fix NoneType error for rating
                            if rating is not None:
                                try:
                                    rating = float(rating)
                                    movie['commentary'] = f"⭐ Your Movie DJ with a certified classic! This {year} masterpiece has a stellar {rating:.1f}/10 rating - it's pure cinematic gold!"
                                except (ValueError, TypeError):
                                    movie['commentary'] = f"⭐ Your Movie DJ with a certified classic! This {year} masterpiece is pure cinematic gold!"
                            else:
                                movie['commentary'] = f"⭐ Your Movie DJ with a certified classic! This {year} masterpiece is pure cinematic gold!"
                            movie['confidence_score'] = 0.75
                            movie['tmdb_id'] = movie['id']
                            recommendations.append(movie)
                            
                except Exception as e:
                    current_app.logger.warning(f"Failed to get top rated movies: {e}")
            
            current_app.logger.info(f"Generated {len(recommendations)} fallback recommendations")
            return recommendations[:count]
            
        except Exception as e:
            current_app.logger.error(f"Fallback recommendation generation failed: {e}")
            return []
    
    def _save_and_return_recommendations(self, user_id, recommendations, source):
        """Save recommendations to database and return results"""
        try:
            # Save recommendations to database
            saved_recommendations = []
            for rec in recommendations:
                try:
                    # Find the local movie that corresponds to this TMDB ID
                    local_movie = Movie.query.filter_by(tmdb_id=rec['tmdb_id']).first()
                    
                    if not local_movie:
                        # If movie doesn't exist locally, create it
                        local_movie = Movie(
                            tmdb_id=rec['tmdb_id'],
                            title=rec.get('title', 'Unknown'),
                            year=rec.get('year'),
                            director=rec.get('director'),
                            poster_url=rec.get('poster_url'),
                            backdrop_url=rec.get('backdrop_url'),
                            rating=rec.get('rating'),
                            vote_count=rec.get('vote_count'),
                            plot=rec.get('plot'),
                            runtime=rec.get('runtime')
                        )
                        
                        # Set genre IDs if available
                        if rec.get('genre_ids'):
                            local_movie.set_genre_ids(rec['genre_ids'])
                        
                        # Set cast if available
                        if rec.get('cast'):
                            local_movie.set_cast(rec['cast'])
                        
                        db.session.add(local_movie)
                        db.session.flush()  # Get the ID without committing
                    
                    # Save recommendation with the local movie ID
                    recommendation = Recommendation(
                        user_id=user_id,
                        movie_id=local_movie.id,
                        ai_commentary=rec['commentary'],
                        action='none'
                    )
                    db.session.add(recommendation)
                    db.session.flush()  # Get the recommendation ID
                    
                    saved_recommendations.append({
                        'id': recommendation.id,
                        'movie': rec,
                        'commentary': rec['commentary'],
                        'confidence_score': rec.get('confidence_score', 0.8),
                        'source': source
                    })
                    
                except Exception as e:
                    current_app.logger.error(f"Failed to save recommendation: {e}")
            
            db.session.commit()
            
            return {
                'success': True,
                'message': f'Generated {len(saved_recommendations)} personalized recommendations using {source}!',
                'recommendations': saved_recommendations,
                'source': source
            }
            
        except Exception as e:
            current_app.logger.error(f"Error saving recommendations: {e}")
            db.session.rollback()
            return {
                'success': False,
                'message': 'Failed to save recommendations. Please try again later.',
                'recommendations': []
            }
    
    def _create_recommendation_prompt(self, watched_movies, count):
        """Create prompt for AI recommendation generation"""
        
        # Analyze user preferences
        genres = {}
        directors = {}
        years = []
        ratings = []
        
        for movie in watched_movies:
            # Count genres
            if movie.get('genre_ids'):
                for genre_id in movie['genre_ids']:
                    genres[genre_id] = genres.get(genre_id, 0) + 1
            
            # Count directors
            if movie.get('director'):
                directors[movie['director']] = directors.get(movie['director'], 0) + 1
            
            # Collect years
            if movie.get('release_date'):
                year = movie['release_date'][:4]
                if year.isdigit():
                    years.append(int(year))
            
            # Collect ratings
            if movie.get('rating'):
                ratings.append(movie['rating'])
        
        # Get top preferences
        top_genres = sorted(genres.items(), key=lambda x: x[1], reverse=True)[:5]
        top_directors = sorted(directors.items(), key=lambda x: x[1], reverse=True)[:3]
        
        # Calculate average rating safely
        avg_rating = sum(ratings)/len(ratings) if ratings else 'N/A'
        
        # Calculate year range safely
        year_range = f"{min(years)}-{max(years)}" if years else 'N/A'
        
        # Create movie list for prompt
        movie_list = []
        for movie in watched_movies[:10]:  # Use top 10 for prompt brevity
            movie_info = f"- {movie.get('title', 'Unknown')} ({movie.get('release_date', 'Unknown')[:4] if movie.get('release_date') else 'Unknown'})"
            if movie.get('director'):
                movie_info += f" by {movie['director']}"
            if movie.get('rating'):
                movie_info += f" - Rated {movie['rating']}/5"
            movie_list.append(movie_info)
        
        prompt = f"""Based on this user's watched movies, suggest {count} new movies they would enjoy.

User's Watched Movies:
{chr(10).join(movie_list)}

User Preferences Analysis:
- Favorite Genres: {', '.join([f'Genre {gid} ({count})' for gid, count in top_genres])}
- Favorite Directors: {', '.join([f'{director} ({count})' for director, count in top_directors])}
- Average Rating: {avg_rating}/5 if avg_rating != 'N/A' else 'N/A'
- Year Range: {year_range}

Please suggest {count} movies that:
1. Match their genre preferences
2. Are by directors they enjoy
3. Have similar themes or styles
4. Are critically acclaimed or highly rated
5. Are from similar time periods

Return ONLY a JSON array with the exact structure specified."""
        
        return prompt
    
    def _validate_recommendation(self, rec):
        """Validate a recommendation has required fields"""
        required_fields = ['title', 'tmdb_id', 'commentary']
        return all(field in rec for field in required_fields)
    
    def _enhance_recommendation_with_tmdb(self, rec):
        """Enhance recommendation with TMDB data"""
        try:
            tmdb_service = self._get_tmdb_service()
            movie_details = tmdb_service.get_movie_details(rec['tmdb_id'])
            
            if movie_details:
                # Merge AI recommendation with TMDB data
                enhanced_rec = {**movie_details, **rec}
                return enhanced_rec
            
            return rec
            
        except Exception as e:
            current_app.logger.warning(f"Failed to enhance recommendation with TMDB: {e}")
            return rec
    
    def _discover_movies_by_genre(self, tmdb_service, genre_id, exclude_ids, limit=5):
        """Use TMDB discover API to find movies by genre"""
        try:
            # Use TMDB discover endpoint with genre filter
            params = {
                'with_genres': genre_id,
                'sort_by': 'popularity.desc',
                'include_adult': False,
                'include_video': False,
                'page': 1
            }
            
            # Make direct API call to discover endpoint
            response = tmdb_service._make_request('/discover/movie', params)
            
            if response and 'results' in response:
                movies = []
                for movie in response['results'][:limit * 2]:  # Get more to filter
                    if movie['id'] not in exclude_ids:
                        # Format movie data
                        formatted_movie = {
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
                        movies.append(formatted_movie)
                        
                        if len(movies) >= limit:
                            break
                
                return movies
            
            return []
            
        except Exception as e:
            current_app.logger.warning(f"Failed to discover movies for genre {genre_id}: {e}")
            return []
    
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
    
    def record_user_feedback(self, user_id, recommendation_id, action):
        """
        Record user feedback on a recommendation
        
        Args:
            user_id: User ID
            recommendation_id: Recommendation ID
            action: 'like' or 'dislike'
        """
        try:
            recommendation = Recommendation.query.filter_by(
                id=recommendation_id,
                user_id=user_id
            ).first()
            
            if not recommendation:
                return False
            
            # Update the recommendation
            recommendation.action = action
            recommendation.feedback_at = datetime.utcnow()
            
            db.session.commit()
            
            current_app.logger.info(f"User {user_id} {action}d recommendation {recommendation_id}")
            return True
            
        except Exception as e:
            current_app.logger.error(f"Failed to record user feedback: {e}")
            db.session.rollback()
            return False

# Singleton instance
ai_recommendation_service = AIRecommendationService() 
import openai
from flask import current_app
from ..database import db, Movie, UserSelection
import json

class AICommentaryService:
    """Service for generating AI-powered movie recommendations commentary"""
    
    def __init__(self):
        self.client = None
    
    def _initialize_client(self):
        """Initialize OpenAI client"""
        try:
            # Check if we're in a Flask app context
            if not current_app:
                return
            
            api_key = current_app.config.get('OPENAI_API_KEY')
            if api_key:
                # Use the newer OpenAI client
                self.client = openai.OpenAI(api_key=api_key)
                current_app.logger.info("OpenAI client initialized successfully")
            else:
                current_app.logger.warning("OpenAI API key not configured")
        except Exception as e:
            if current_app:
                current_app.logger.error(f"Failed to initialize OpenAI client: {e}")
    
    def generate_commentary(self, user_id, movie_id):
        """Generate personalized commentary for a movie recommendation"""
        try:
            # Initialize client if not already done
            if self.client is None:
                self._initialize_client()
            
            if not self.client:
                return self._get_fallback_commentary()
            
            # Get user's selected movies
            user_selections = UserSelection.query.filter_by(user_id=user_id).all()
            selected_movies = [sel.movie for sel in user_selections]
            
            # Get the recommended movie
            recommended_movie = Movie.query.get(movie_id)
            
            if not recommended_movie or not selected_movies:
                return self._get_fallback_commentary()
            
            # Create prompt
            prompt = self._create_commentary_prompt(selected_movies, recommended_movie)
            
            # Generate commentary using OpenAI
            try:
                response = self.client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {
                            "role": "system",
                            "content": "You are an enthusiastic movie expert making personalized recommendations. Be conversational and engaging like a knowledgeable friend making recommendations."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    max_tokens=150,
                    temperature=0.7
                )
                
                if response.choices and response.choices[0].message:
                    commentary = response.choices[0].message.content.strip()
                    return self._clean_commentary(commentary)
                
            except Exception as e:
                current_app.logger.error(f"OpenAI API error: {e}")
                return self._get_fallback_commentary()
            
            return self._get_fallback_commentary()
            
        except Exception as e:
            current_app.logger.error(f"Error generating AI commentary: {e}")
            return self._get_fallback_commentary()
    
    def generate_recommendation_explanation(self, selected_movies, recommended_movie):
        """
        Generate AI commentary explaining why a specific movie was recommended.
        
        Args:
            selected_movies: List of UserMovieSelection objects (user's selections)
            recommended_movie: Movie dictionary from recommendation engine
        
        Returns:
            String explaining why the movie was recommended
        """
        try:
            # Extract key information
            selected_titles = [movie.title for movie in selected_movies if movie.title]
            selected_genres = []
            for movie in selected_movies:
                if movie.genre_ids:
                    selected_genres.extend(movie.genre_ids)
            
            # Get genre names for better explanations
            genre_names = self._get_genre_names(selected_genres)
            recommended_genres = self._get_genre_names(recommended_movie.get('genre_ids', []))
            
            # Build explanation based on recommendation source
            source = recommended_movie.get('recommendation_source', 'similarity')
            confidence = recommended_movie.get('confidence_score', 0.0)
            
            if source == 'genre_similarity':
                explanation = self._explain_genre_similarity(
                    recommended_movie, selected_titles, genre_names, recommended_genres, confidence
                )
            elif source == 'similar_movies':
                explanation = self._explain_similar_movies(
                    recommended_movie, selected_titles, confidence
                )
            elif source == 'popular_in_genres':
                explanation = self._explain_popular_in_genres(
                    recommended_movie, selected_titles, genre_names, confidence
                )
            else:
                explanation = self._explain_general_recommendation(
                    recommended_movie, selected_titles, confidence
                )
            
            return explanation
            
        except Exception as e:
            current_app.logger.error(f"Error generating recommendation explanation: {str(e)}")
            return f"Based on your movie preferences, we think you'll enjoy {recommended_movie.get('title', 'this film')}."

    def _create_commentary_prompt(self, selected_movies, recommended_movie):
        """Create a prompt for AI commentary generation"""
        # Format user's favorite movies
        favorites_list = []
        for movie in selected_movies[:5]:  # Use top 5 for prompt brevity
            favorites_list.append(f"- {movie.title} ({movie.year}) by {movie.director or 'Unknown'}")
        
        favorites_text = "\n".join(favorites_list)
        
        # Get recommended movie details
        rec_genres = self._get_genre_names(recommended_movie.get_genre_ids())
        rec_cast = ", ".join(recommended_movie.get_cast()[:3]) if recommended_movie.get_cast() else "Unknown"
        
        prompt = f"""You are an enthusiastic movie expert making personalized recommendations. 

User's favorite movies:
{favorites_text}

Recommended movie: {recommended_movie.title} ({recommended_movie.year})
Director: {recommended_movie.director or 'Unknown'}
Genres: {", ".join(rec_genres)}
Cast: {rec_cast}
Plot: {recommended_movie.plot[:200]}...

Generate a personalized, enthusiastic 2-3 sentence explanation for why this movie would appeal to this user. Focus on connections to their favorites, similar themes, directors, or genres. Be conversational and engaging like a knowledgeable friend making recommendations.

Commentary:"""
        
        return prompt
    
    def _explain_genre_similarity(self, movie, selected_titles, user_genres, movie_genres, confidence):
        """Explain recommendation based on genre similarity."""
        try:
            title = movie.get('title', 'this film')
            year = movie.get('release_date', '')[:4] if movie.get('release_date') else ''
            
            # Find common genres
            common_genres = set(user_genres) & set(movie_genres)
            
            if common_genres:
                genre_text = ', '.join(list(common_genres)[:2])  # Limit to 2 genres
                if len(common_genres) > 2:
                    genre_text += f" and {len(common_genres) - 2} other genres"
                
                if confidence > 0.7:
                    strength = "strongly"
                elif confidence > 0.4:
                    strength = "well"
                else:
                    strength = "moderately"
                
                explanation = f"Since you love {genre_text} films like {', '.join(selected_titles[:2])}, "
                explanation += f"'{title}' {year and f'({year})' or ''} should be a {strength} appealing choice. "
                explanation += f"It shares the same cinematic DNA that makes your favorites so enjoyable."
                
            else:
                explanation = f"'{title}' {year and f'({year})' or ''} represents a natural evolution "
                explanation += f"from your current favorites. While it explores different territory, "
                explanation += f"it maintains the quality and storytelling you appreciate in films like "
                explanation += f"{', '.join(selected_titles[:2])}."
            
            return explanation
            
        except Exception as e:
            current_app.logger.error(f"Error in genre similarity explanation: {str(e)}")
            return f"'{movie.get('title', 'This film')}' aligns well with your taste in movies."

    def _explain_similar_movies(self, movie, selected_titles, confidence):
        """Explain recommendation based on similar movies."""
        try:
            title = movie.get('title', 'this film')
            year = movie.get('release_date', '')[:4] if movie.get('release_date') else ''
            
            if confidence > 0.6:
                explanation = f"'{title}' {year and f'({year})' or ''} is remarkably similar to "
                explanation += f"your favorites like {', '.join(selected_titles[:2])}. "
                explanation += f"It captures the same essence, pacing, and narrative style that "
                explanation += f"clearly resonates with your cinematic preferences."
            else:
                explanation = f"'{title}' {year and f'({year})' or ''} shares thematic elements "
                explanation += f"with films you've selected, particularly {selected_titles[0] if selected_titles else 'your favorites'}. "
                explanation += f"While it may explore different angles, it maintains the core qualities "
                explanation += f"you appreciate in storytelling."
            
            return explanation
            
        except Exception as e:
            current_app.logger.error(f"Error in similar movies explanation: {str(e)}")
            return f"'{movie.get('title', 'This film')}' is similar to movies you enjoy."

    def _explain_popular_in_genres(self, movie, selected_titles, user_genres, confidence):
        """Explain recommendation based on popularity in preferred genres."""
        try:
            title = movie.get('title', 'this film')
            year = movie.get('release_date', '')[:4] if movie.get('release_date') else ''
            rating = movie.get('vote_average', 0)
            popularity = movie.get('popularity', 0)
            
            explanation = f"'{title}' {year and f'({year})' or ''} is a standout film in genres you love. "
            
            if rating > 7.5:
                explanation += f"With an impressive {rating}/10 rating, it's critically acclaimed "
                explanation += f"and highly regarded by audiences who share your taste in "
                explanation += f"{', '.join(user_genres[:2]) if user_genres else 'cinema'}."
            elif popularity > 50:
                explanation += f"It's gaining significant buzz and popularity, suggesting it resonates "
                explanation += f"with viewers who appreciate the same cinematic elements you do."
            else:
                explanation += f"It represents the kind of quality storytelling that makes your "
                explanation += f"favorite genres so compelling."
            
            explanation += f" Based on your selections like {', '.join(selected_titles[:2])}, "
            explanation += f"this should be right up your alley."
            
            return explanation
            
        except Exception as e:
            current_app.logger.error(f"Error in popular in genres explanation: {str(e)}")
            return f"'{movie.get('title', 'This film')}' is highly regarded in genres you enjoy."

    def _explain_general_recommendation(self, movie, selected_titles, confidence):
        """Generate a general explanation for recommendations."""
        try:
            title = movie.get('title', 'this film')
            year = movie.get('release_date', '')[:4] if movie.get('release_date') else ''
            
            explanation = f"'{title}' {year and f'({year})' or ''} represents the kind of cinematic "
            explanation += f"experience that aligns with your movie preferences. "
            
            if selected_titles:
                explanation += f"Drawing from what makes films like {', '.join(selected_titles[:2])} "
                explanation += f"so appealing to you, this recommendation captures similar themes, "
                explanation += f"storytelling approaches, or emotional resonance."
            else:
                explanation += f"Our analysis of your selections suggests this film shares the "
                explanation += f"qualities and characteristics you value in cinema."
            
            return explanation
            
        except Exception as e:
            current_app.logger.error(f"Error in general explanation: {str(e)}")
            return f"'{movie.get('title', 'This film')}' should appeal to your taste in movies."

    def _get_genre_names(self, genre_ids):
        """Convert genre IDs to genre names"""
        # This is a simplified mapping - in production, you'd fetch from TMDB
        genre_map = {
            28: "Action", 12: "Adventure", 16: "Animation", 35: "Comedy",
            80: "Crime", 99: "Documentary", 18: "Drama", 10751: "Family",
            14: "Fantasy", 36: "History", 27: "Horror", 10402: "Music",
            9648: "Mystery", 10749: "Romance", 878: "Science Fiction",
            10770: "TV Movie", 53: "Thriller", 10752: "War", 37: "Western"
        }
        
        return [genre_map.get(gid, f"Genre {gid}") for gid in genre_ids if gid in genre_map]
    
    def _clean_commentary(self, commentary):
        """Clean and format the AI-generated commentary"""
        # Remove any unwanted prefixes or suffixes
        commentary = commentary.strip()
        
        # Remove common AI response prefixes
        prefixes_to_remove = [
            "Commentary:",
            "Recommendation:",
            "Here's why:",
            "I recommend this because"
        ]
        
        for prefix in prefixes_to_remove:
            if commentary.lower().startswith(prefix.lower()):
                commentary = commentary[len(prefix):].strip()
        
        # Ensure proper sentence ending
        if commentary and not commentary.endswith(('.', '!', '?')):
            commentary += '.'
        
        return commentary
    
    def _get_fallback_commentary(self):
        """Provide fallback commentary when AI is unavailable"""
        fallback_messages = [
            "This movie matches your taste preferences and comes highly recommended!",
            "Based on your selections, I think you'll really enjoy this one.",
            "This film shares similar themes and style with your favorite movies.",
            "Here's a great pick that aligns with your movie preferences!",
            "I selected this movie because it has elements you've enjoyed before."
        ]
        
        import random
        return random.choice(fallback_messages)

# Singleton instance
ai_commentary_service = AICommentaryService()
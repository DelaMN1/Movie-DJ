#!/usr/bin/env python3
"""
Movie DJ - Alternative Recommendation Model Training Script

This script trains a recommendation model using scikit-learn instead of scikit-surprise
to avoid compilation issues on Windows systems.

Usage:
    python train_model_alternative.py [--top-n 10] [--algorithm cosine]

Requirements:
    - scikit-learn (already included in requirements.txt)
    - Existing database with watched_movies table
    - TMDB API key for movie metadata
"""

import os
import sys
import argparse
import logging
from datetime import datetime
from typing import List, Dict, Tuple
import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.decomposition import NMF
from sklearn.preprocessing import StandardScaler
import warnings
warnings.filterwarnings('ignore')

# Add the app directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('train_model_alternative.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class AlternativeMovieRecommendationTrainer:
    """Alternative trainer class using scikit-learn instead of Surprise"""
    
    def __init__(self, app_instance=None):
        """Initialize the trainer with Flask app context"""
        self.app = app_instance
        self.model = None
        self.trained = False
        self.algorithm = 'cosine'
        self.user_movie_matrix = None
        self.movie_ids = None
        self.user_ids = None
        
    def _get_app_context(self):
        """Get Flask app context"""
        if self.app:
            return self.app.app_context()
        else:
            # Create app context if not provided
            from app.backend import create_app
            app = create_app()
            return app.app_context()
    
    def load_watched_data(self) -> pd.DataFrame:
        """
        Load watched movies data from database
        
        Returns:
            DataFrame with columns: user_id, movie_id, rating, timestamp
        """
        with self._get_app_context():
            from app.backend.database import db, UserWatchedMovie
            from app.backend.models import User
            
            logger.info("Loading watched movies data from database...")
            
            # Query all watched movies with user and movie info
            watched_movies = db.session.query(
                UserWatchedMovie.user_id,
                UserWatchedMovie.movie_id,
                UserWatchedMovie.tmdb_id,
                UserWatchedMovie.rating,
                UserWatchedMovie.watched_at
            ).all()
            
            if not watched_movies:
                logger.warning("No watched movies found in database")
                return pd.DataFrame()
            
            # Convert to DataFrame
            data = []
            for wm in watched_movies:
                # Use a default rating of 3.5 if no rating provided
                rating = wm.rating if wm.rating is not None else 3.5
                
                # Convert timestamp to Unix timestamp
                timestamp = int(wm.watched_at.timestamp()) if wm.watched_at else 0
                
                data.append({
                    'user_id': wm.user_id,
                    'movie_id': wm.tmdb_id,  # Use TMDB ID for consistency
                    'rating': rating,
                    'timestamp': timestamp
                })
            
            df = pd.DataFrame(data)
            logger.info(f"Loaded {len(df)} watched movie records")
            
            return df
    
    def prepare_user_movie_matrix(self, df: pd.DataFrame):
        """
        Create user-movie rating matrix
        
        Args:
            df: DataFrame with watched movies data
        """
        if df.empty:
            raise ValueError("No data available for training")
        
        # Create pivot table (user-movie matrix)
        self.user_movie_matrix = df.pivot_table(
            index='user_id', 
            columns='movie_id', 
            values='rating', 
            fill_value=0
        )
        
        # Store user and movie IDs for later use
        self.user_ids = self.user_movie_matrix.index.tolist()
        self.movie_ids = self.user_movie_matrix.columns.tolist()
        
        logger.info(f"Created user-movie matrix: {self.user_movie_matrix.shape[0]} users x {self.user_movie_matrix.shape[1]} movies")
        
        return self.user_movie_matrix
    
    def train_model(self, algorithm: str = 'cosine', **kwargs) -> bool:
        """
        Train the recommendation model
        
        Args:
            algorithm: Algorithm to use ('cosine', 'nmf')
            **kwargs: Additional parameters for the algorithm
            
        Returns:
            True if training successful, False otherwise
        """
        try:
            # Load and prepare data
            df = self.load_watched_data()
            if df.empty:
                logger.error("No data available for training")
                return False
            
            # Create user-movie matrix
            self.prepare_user_movie_matrix(df)
            
            # Select algorithm
            if algorithm.lower() == 'cosine':
                # For cosine similarity, we don't need to train a model
                # We'll compute similarities on-demand
                self.model = 'cosine'
                logger.info("Using cosine similarity for recommendations")
                
            elif algorithm.lower() == 'nmf':
                # Non-negative Matrix Factorization
                n_components = kwargs.get('n_components', min(50, min(self.user_movie_matrix.shape)))
                self.model = NMF(
                    n_components=n_components,
                    random_state=42,
                    max_iter=200,
                    **kwargs
                )
                
                # Fit the model
                logger.info(f"Training NMF model with {n_components} components...")
                self.model.fit(self.user_movie_matrix)
                logger.info("NMF model training completed")
                
            else:
                raise ValueError(f"Unsupported algorithm: {algorithm}")
            
            self.algorithm = algorithm
            self.trained = True
            
            logger.info("Model training completed successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error training model: {e}")
            return False
    
    def generate_recommendations(self, top_n: int = 10) -> Dict[int, List[Tuple[int, float]]]:
        """
        Generate recommendations for all users
        
        Args:
            top_n: Number of top recommendations per user
            
        Returns:
            Dictionary mapping user_id to list of (movie_id, score) tuples
        """
        if not self.trained:
            logger.error("Model not trained")
            return {}
        
        try:
            with self._get_app_context():
                from app.backend.database import db, UserWatchedMovie, Recommendation
                from app.backend.models import User
                
                logger.info("Generating recommendations for all users...")
                
                # Get all users
                users = User.query.all()
                all_recommendations = {}
                
                for user in users:
                    try:
                        # Get user's watched movies
                        watched_movies = UserWatchedMovie.query.filter_by(user_id=user.id).all()
                        watched_tmdb_ids = {wm.tmdb_id for wm in watched_movies}
                        
                        # Get candidate movies from TMDB
                        from app.backend.services.tmdb_service import get_tmdb_service
                        tmdb_service = get_tmdb_service()
                        
                        # Get popular movies from different categories
                        candidate_movies = set()
                        
                        # Get popular movies
                        popular_movies = tmdb_service.get_popular_movies(limit=100)
                        for movie in popular_movies:
                            candidate_movies.add(movie['id'])
                        
                        # Get top rated movies
                        top_rated_movies = tmdb_service.get_top_rated_movies(limit=100)
                        for movie in top_rated_movies:
                            candidate_movies.add(movie['id'])
                        
                        # Get now playing movies
                        now_playing_movies = tmdb_service.get_now_playing_movies(limit=50)
                        for movie in now_playing_movies:
                            candidate_movies.add(movie['id'])
                        
                        # Remove already watched movies
                        candidate_movies = candidate_movies - watched_tmdb_ids
                        
                        # Generate recommendations based on algorithm
                        if self.algorithm == 'cosine':
                            recommendations = self._cosine_recommendations(user.id, candidate_movies, top_n)
                        elif self.algorithm == 'nmf':
                            recommendations = self._nmf_recommendations(user.id, candidate_movies, top_n)
                        else:
                            recommendations = []
                        
                        all_recommendations[user.id] = recommendations
                        
                        logger.info(f"Generated {len(recommendations)} recommendations for user {user.id}")
                        
                    except Exception as e:
                        logger.error(f"Error generating recommendations for user {user.id}: {e}")
                        continue
                
                return all_recommendations
                
        except Exception as e:
            logger.error(f"Error generating recommendations: {e}")
            return {}
    
    def _cosine_recommendations(self, user_id: int, candidate_movies: set, top_n: int) -> List[Tuple[int, float]]:
        """Generate recommendations using cosine similarity"""
        try:
            # Check if user exists in our matrix
            if user_id not in self.user_ids:
                return []
            
            # Get user's ratings
            user_idx = self.user_ids.index(user_id)
            user_ratings = self.user_movie_matrix.iloc[user_idx].values
            
            # Calculate similarities with other users
            similarities = cosine_similarity([user_ratings], self.user_movie_matrix.values)[0]
            
            # Get top similar users (excluding self)
            similar_users = np.argsort(similarities)[::-1][1:6]  # Top 5 similar users
            
            # Collect recommendations from similar users
            movie_scores = {}
            
            for similar_user_idx in similar_users:
                similar_user_id = self.user_ids[similar_user_idx]
                similarity_score = similarities[similar_user_idx]
                
                # Get movies rated by similar user
                similar_user_ratings = self.user_movie_matrix.iloc[similar_user_idx]
                # Lower threshold to include more movies
                high_rated_movies = similar_user_ratings[similar_user_ratings >= 3.0].index
                
                for movie_id in high_rated_movies:
                    if movie_id in candidate_movies:
                        if movie_id not in movie_scores:
                            movie_scores[movie_id] = 0
                        movie_scores[movie_id] += similarity_score * similar_user_ratings[movie_id]
            
            # If no recommendations from similar users, use fallback approach
            if not movie_scores:
                # Use simple popularity-based recommendations
                for movie_id in candidate_movies:
                    # Assign a random score between 0.5 and 1.0 for diversity
                    import random
                    movie_scores[movie_id] = random.uniform(0.5, 1.0)
            
            # Sort by score and return top N
            sorted_movies = sorted(movie_scores.items(), key=lambda x: x[1], reverse=True)
            return sorted_movies[:top_n]
            
        except Exception as e:
            logger.error(f"Error in cosine recommendations: {e}")
            return []
    
    def _nmf_recommendations(self, user_id: int, candidate_movies: set, top_n: int) -> List[Tuple[int, float]]:
        """Generate recommendations using NMF"""
        try:
            # Check if user exists in our matrix
            if user_id not in self.user_ids:
                return []
            
            # Get user's ratings
            user_idx = self.user_ids.index(user_id)
            user_ratings = self.user_movie_matrix.iloc[user_idx].values.reshape(1, -1)
            
            # Transform user ratings using NMF
            user_factors = self.model.transform(user_ratings)
            
            # Reconstruct ratings
            predicted_ratings = np.dot(user_factors, self.model.components_)[0]
            
            # Create movie_id to rating mapping
            movie_ratings = dict(zip(self.movie_ids, predicted_ratings))
            
            # Filter to candidate movies and sort
            candidate_ratings = [(movie_id, movie_ratings.get(movie_id, 0)) 
                               for movie_id in candidate_movies 
                               if movie_id in movie_ratings]
            
            # Sort by predicted rating and return top N
            sorted_movies = sorted(candidate_ratings, key=lambda x: x[1], reverse=True)
            return sorted_movies[:top_n]
            
        except Exception as e:
            logger.error(f"Error in NMF recommendations: {e}")
            return []
    
    def save_recommendations(self, recommendations: Dict[int, List[Tuple[int, float]]]) -> bool:
        """
        Save recommendations to database
        
        Args:
            recommendations: Dictionary of user recommendations
            
        Returns:
            True if successful, False otherwise
        """
        try:
            with self._get_app_context():
                from app.backend.database import db, Recommendation, Movie
                from app.backend.services.tmdb_service import get_tmdb_service
                
                logger.info("Saving recommendations to database...")
                
                # Clear existing recommendations
                db.session.query(Recommendation).delete()
                db.session.commit()
                
                tmdb_service = get_tmdb_service()
                saved_count = 0
                
                for user_id, user_recommendations in recommendations.items():
                    for movie_id, score in user_recommendations:
                        try:
                            # Get or create movie record
                            movie = Movie.query.filter_by(tmdb_id=movie_id).first()
                            
                            if not movie:
                                # Get movie details from TMDB
                                movie_details = tmdb_service.get_movie_details(movie_id)
                                if movie_details:
                                    movie = Movie(
                                        tmdb_id=movie_id,
                                        title=movie_details.get('title', 'Unknown'),
                                        year=movie_details.get('release_date', '')[:4] if movie_details.get('release_date') else None,
                                        director=movie_details.get('director'),
                                        poster_url=movie_details.get('poster_url'),
                                        backdrop_url=movie_details.get('backdrop_url'),
                                        rating=movie_details.get('vote_average'),
                                        vote_count=movie_details.get('vote_count'),
                                        plot=movie_details.get('overview'),
                                        runtime=movie_details.get('runtime')
                                    )
                                    
                                    # Set genre IDs if available
                                    if movie_details.get('genre_ids'):
                                        movie.set_genre_ids(movie_details['genre_ids'])
                                    
                                    # Set cast if available
                                    if movie_details.get('cast'):
                                        movie.set_cast(movie_details['cast'])
                                    
                                    db.session.add(movie)
                                    db.session.flush()  # Get the ID without committing
                            
                            if movie:
                                # Create recommendation record
                                recommendation = Recommendation(
                                    user_id=user_id,
                                    movie_id=movie.id,
                                    ai_commentary=f"ML recommendation ({self.algorithm}, score: {score:.2f})",
                                    action='none'
                                )
                                db.session.add(recommendation)
                                saved_count += 1
                            
                        except Exception as e:
                            logger.warning(f"Failed to save recommendation for user {user_id}, movie {movie_id}: {e}")
                            continue
                
                db.session.commit()
                logger.info(f"Saved {saved_count} recommendations to database")
                return True
                
        except Exception as e:
            logger.error(f"Error saving recommendations: {e}")
            db.session.rollback()
            return False
    
    def run_training_pipeline(self, algorithm: str = 'cosine', top_n: int = 10, **kwargs) -> bool:
        """
        Run the complete training pipeline
        
        Args:
            algorithm: Algorithm to use
            top_n: Number of recommendations per user
            **kwargs: Additional parameters
            
        Returns:
            True if successful, False otherwise
        """
        logger.info("Starting alternative recommendation model training pipeline...")
        
        # Step 1: Train model
        if not self.train_model(algorithm, **kwargs):
            return False
        
        # Step 2: Generate recommendations
        recommendations = self.generate_recommendations(top_n)
        if not recommendations:
            logger.warning("No recommendations generated")
            return False
        
        # Step 3: Save recommendations
        if not self.save_recommendations(recommendations):
            return False
        
        logger.info("Alternative training pipeline completed successfully")
        return True

def main():
    """Main function to run the training script"""
    parser = argparse.ArgumentParser(description='Train movie recommendation model (alternative)')
    parser.add_argument('--algorithm', choices=['cosine', 'nmf'], default='cosine',
                       help='Algorithm to use (default: cosine)')
    parser.add_argument('--top-n', type=int, default=10,
                       help='Number of top recommendations per user (default: 10)')
    parser.add_argument('--n-components', type=int, default=50,
                       help='Number of components for NMF (default: 50)')
    
    args = parser.parse_args()
    
    # Create trainer and run pipeline
    trainer = AlternativeMovieRecommendationTrainer()
    
    success = trainer.run_training_pipeline(
        algorithm=args.algorithm,
        top_n=args.top_n,
        n_components=args.n_components
    )
    
    if success:
        logger.info("Alternative training completed successfully!")
        sys.exit(0)
    else:
        logger.error("Alternative training failed!")
        sys.exit(1)

if __name__ == '__main__':
    main() 
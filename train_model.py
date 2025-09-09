#!/usr/bin/env python3
"""
Movie DJ - Recommendation Model Training Script

This script trains a collaborative filtering model using the Surprise library
to generate personalized movie recommendations based on user's watched movies.

Usage:
    python train_model.py [--top-n 10] [--algorithm svd]

Requirements:
    - Surprise library for collaborative filtering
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

# Add the app directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

try:
    from surprise import SVD, KNNBasic, Dataset, Reader
    from surprise.model_selection import cross_validate
    from surprise.accuracy import rmse, mae
    SURPRISE_AVAILABLE = True
except ImportError:
    print("Warning: Surprise library not available. Install with: pip install scikit-surprise")
    SURPRISE_AVAILABLE = False

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('train_model.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class MovieRecommendationTrainer:
    """Trainer class for movie recommendation models"""
    
    def __init__(self, app_instance=None):
        """Initialize the trainer with Flask app context"""
        self.app = app_instance
        self.model = None
        self.trained = False
        self.algorithm = 'svd'
        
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
                
                # Convert timestamp to Unix timestamp for Surprise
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
    
    def prepare_data(self, df: pd.DataFrame) -> Dataset:
        """
        Prepare data for Surprise library
        
        Args:
            df: DataFrame with watched movies data
            
        Returns:
            Surprise Dataset object
        """
        if df.empty:
            raise ValueError("No data available for training")
        
        # Define rating scale (1-5 stars)
        reader = Reader(rating_scale=(1, 5))
        
        # Create dataset
        data = Dataset.load_from_df(df[['user_id', 'movie_id', 'rating']], reader)
        
        logger.info(f"Prepared dataset with {len(df)} ratings from {df['user_id'].nunique()} users for {df['movie_id'].nunique()} movies")
        
        return data
    
    def train_model(self, algorithm: str = 'svd', **kwargs) -> bool:
        """
        Train the recommendation model
        
        Args:
            algorithm: Algorithm to use ('svd', 'knn')
            **kwargs: Additional parameters for the algorithm
            
        Returns:
            True if training successful, False otherwise
        """
        if not SURPRISE_AVAILABLE:
            logger.error("Surprise library not available")
            return False
        
        try:
            # Load and prepare data
            df = self.load_watched_data()
            if df.empty:
                logger.error("No data available for training")
                return False
            
            data = self.prepare_data(df)
            
            # Select algorithm
            if algorithm.lower() == 'svd':
                self.model = SVD(
                    n_factors=100,
                    n_epochs=20,
                    lr_all=0.005,
                    reg_all=0.02,
                    **kwargs
                )
            elif algorithm.lower() == 'knn':
                self.model = KNNBasic(
                    k=40,
                    min_k=1,
                    sim_options={'name': 'cosine', 'user_based': False},
                    **kwargs
                )
            else:
                raise ValueError(f"Unsupported algorithm: {algorithm}")
            
            # Train the model
            logger.info(f"Training {algorithm.upper()} model...")
            trainset = data.build_full_trainset()
            self.model.fit(trainset)
            
            # Cross-validation
            logger.info("Performing cross-validation...")
            cv_results = cross_validate(self.model, data, measures=['RMSE', 'MAE'], cv=5, verbose=True)
            
            logger.info(f"Cross-validation results:")
            logger.info(f"  RMSE: {cv_results['test_rmse'].mean():.3f} (+/- {cv_results['test_rmse'].std() * 2:.3f})")
            logger.info(f"  MAE:  {cv_results['test_mae'].mean():.3f} (+/- {cv_results['test_mae'].std() * 2:.3f})")
            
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
        if not self.trained or not self.model:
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
                        
                        # Get all movies from TMDB (popular movies)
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
                        
                        # Generate predictions for candidate movies
                        predictions = []
                        for movie_id in candidate_movies:
                            try:
                                pred = self.model.predict(user.id, movie_id)
                                predictions.append((movie_id, pred.est))
                            except Exception as e:
                                logger.debug(f"Could not predict for user {user.id}, movie {movie_id}: {e}")
                                continue
                        
                        # Sort by prediction score and take top N
                        predictions.sort(key=lambda x: x[1], reverse=True)
                        top_recommendations = predictions[:top_n]
                        
                        all_recommendations[user.id] = top_recommendations
                        
                        logger.info(f"Generated {len(top_recommendations)} recommendations for user {user.id}")
                        
                    except Exception as e:
                        logger.error(f"Error generating recommendations for user {user.id}: {e}")
                        continue
                
                return all_recommendations
                
        except Exception as e:
            logger.error(f"Error generating recommendations: {e}")
            return {}
    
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
                                    ai_commentary=f"ML recommendation (score: {score:.2f})",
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
    
    def run_training_pipeline(self, algorithm: str = 'svd', top_n: int = 10, **kwargs) -> bool:
        """
        Run the complete training pipeline
        
        Args:
            algorithm: Algorithm to use
            top_n: Number of recommendations per user
            **kwargs: Additional parameters
            
        Returns:
            True if successful, False otherwise
        """
        logger.info("Starting recommendation model training pipeline...")
        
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
        
        logger.info("Training pipeline completed successfully")
        return True

def main():
    """Main function to run the training script"""
    parser = argparse.ArgumentParser(description='Train movie recommendation model')
    parser.add_argument('--algorithm', choices=['svd', 'knn'], default='svd',
                       help='Algorithm to use (default: svd)')
    parser.add_argument('--top-n', type=int, default=10,
                       help='Number of top recommendations per user (default: 10)')
    parser.add_argument('--n-factors', type=int, default=100,
                       help='Number of factors for SVD (default: 100)')
    parser.add_argument('--n-epochs', type=int, default=20,
                       help='Number of epochs for SVD (default: 20)')
    
    args = parser.parse_args()
    
    # Create trainer and run pipeline
    trainer = MovieRecommendationTrainer()
    
    success = trainer.run_training_pipeline(
        algorithm=args.algorithm,
        top_n=args.top_n,
        n_factors=args.n_factors,
        n_epochs=args.n_epochs
    )
    
    if success:
        logger.info("Training completed successfully!")
        sys.exit(0)
    else:
        logger.error("Training failed!")
        sys.exit(1)

if __name__ == '__main__':
    main() 
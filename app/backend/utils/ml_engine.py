"""
Machine Learning recommendation engine for Movie DJ application.
Implements content-based filtering using TF-IDF and cosine similarity.
"""
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer, CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from typing import List, Dict, Any, Optional, Tuple
import re

class MovieRecommendationEngine:
    """
    Content-based movie recommendation engine using TF-IDF and cosine similarity.
    """
    
    def __init__(self, method='tfidf'):
        """
        Initialize the recommendation engine.
        
        Args:
            method (str): Vectorization method ('tfidf' or 'count')
        """
        self.method = method
        self.vectorizer = None
        self.feature_matrix = None
        self.similarity_matrix = None
        self.data = None
        self.is_trained = False
        
    def prepare_features(self, data: pd.DataFrame) -> bool:
        """
        Prepare features from the processed movie data.
        
        Args:
            data (pd.DataFrame): Processed movie data
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            self.data = data.copy()
            
            # Use combined_features column if available, otherwise use title
            if 'combined_features' in data.columns:
                features = data['combined_features'].fillna('')
            else:
                features = data['title'].fillna('')
            
            # Clean and preprocess text features
            features = features.apply(self._clean_text)
            
            # Initialize vectorizer based on method
            if self.method == 'tfidf':
                self.vectorizer = TfidfVectorizer(
                    max_features=5000,
                    stop_words='english',
                    ngram_range=(1, 2),
                    min_df=1,
                    max_df=0.8
                )
            else:  # count vectorizer
                self.vectorizer = CountVectorizer(
                    max_features=5000,
                    stop_words='english',
                    ngram_range=(1, 2),
                    min_df=1,
                    max_df=0.8
                )
            
            # Fit and transform features
            self.feature_matrix = self.vectorizer.fit_transform(features)
            
            return True
            
        except Exception as e:
            print(f"Error preparing features: {e}")
            return False
    
    def train_model(self) -> bool:
        """
        Train the recommendation model by computing similarity matrix.
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            if self.feature_matrix is None:
                print("Features not prepared. Call prepare_features first.")
                return False
            
            # Compute cosine similarity matrix
            self.similarity_matrix = cosine_similarity(self.feature_matrix)
            self.is_trained = True
            
            return True
            
        except Exception as e:
            print(f"Error training model: {e}")
            return False
    
    def get_recommendations(self, movie_title: str, num_recommendations: int = 10) -> Dict[str, Any]:
        """
        Get movie recommendations based on a given movie title.
        
        Args:
            movie_title (str): Title of the movie to base recommendations on
            num_recommendations (int): Number of recommendations to return
            
        Returns:
            dict: Recommendations with metadata
        """
        if not self.is_trained:
            return {"error": "Model not trained. Call train_model first."}
        
        if self.data is None:
            return {"error": "No data available."}
        
        # Find the movie index
        movie_idx = self._find_movie_index(movie_title)
        if movie_idx is None:
            return {
                "error": f"Movie '{movie_title}' not found in the dataset.",
                "suggestions": self._get_similar_titles(movie_title)
            }
        
        try:
            # Get similarity scores for the movie
            similarity_scores = list(enumerate(self.similarity_matrix[movie_idx]))
            
            # Sort by similarity score (excluding the movie itself)
            similarity_scores = sorted(similarity_scores, key=lambda x: x[1], reverse=True)
            
            # Get top recommendations (excluding the input movie)
            recommendations = []
            count = 0
            for idx, score in similarity_scores[1:]:  # Skip the first one (itself)
                if count >= num_recommendations:
                    break
                
                movie_info = self._get_movie_info(idx, score)
                recommendations.append(movie_info)
                count += 1
            
            return {
                "input_movie": self.data.iloc[movie_idx]['title'],
                "recommendations": recommendations,
                "total_found": len(recommendations)
            }
            
        except Exception as e:
            return {"error": f"Error generating recommendations: {e}"}
    
    def get_random_recommendations(self, num_recommendations: int = 10) -> Dict[str, Any]:
        """
        Get random movie recommendations when no specific movie is provided.
        
        Args:
            num_recommendations (int): Number of recommendations to return
            
        Returns:
            dict: Random recommendations
        """
        if self.data is None:
            return {"error": "No data available."}
        
        try:
            # Get random sample of movies
            sample_size = min(num_recommendations, len(self.data))
            random_indices = np.random.choice(len(self.data), sample_size, replace=False)
            
            recommendations = []
            for idx in random_indices:
                movie_info = self._get_movie_info(idx, score=0.0)
                recommendations.append(movie_info)
            
            return {
                "type": "random",
                "recommendations": recommendations,
                "total_found": len(recommendations)
            }
            
        except Exception as e:
            return {"error": f"Error generating random recommendations: {e}"}
    
    def _find_movie_index(self, movie_title: str) -> Optional[int]:
        """
        Find the index of a movie by title (case-insensitive with fuzzy matching).
        
        Args:
            movie_title (str): Movie title to search for
            
        Returns:
            int or None: Index of the movie if found, None otherwise
        """
        if self.data is None:
            return None
        
        # Try exact match first (case-insensitive)
        exact_match = self.data[self.data['title'].str.lower() == movie_title.lower()]
        if not exact_match.empty:
            return exact_match.index[0]
        
        # Try partial match
        partial_match = self.data[self.data['title'].str.lower().str.contains(
            movie_title.lower(), na=False, regex=False)]
        if not partial_match.empty:
            return partial_match.index[0]
        
        return None
    
    def _get_similar_titles(self, movie_title: str, max_suggestions: int = 5) -> List[str]:
        """
        Get similar movie titles for suggestions when exact match is not found.
        
        Args:
            movie_title (str): Movie title to find similar titles for
            max_suggestions (int): Maximum number of suggestions
            
        Returns:
            list: List of similar movie titles
        """
        if self.data is None:
            return []
        
        # Simple approach: find titles that contain any word from the input
        words = movie_title.lower().split()
        suggestions = []
        
        for title in self.data['title']:
            title_lower = title.lower()
            if any(word in title_lower for word in words):
                suggestions.append(title)
                if len(suggestions) >= max_suggestions:
                    break
        
        return suggestions
    
    def _get_movie_info(self, idx: int, score: float) -> Dict[str, Any]:
        """
        Get movie information for a given index.
        
        Args:
            idx (int): Movie index
            score (float): Similarity score
            
        Returns:
            dict: Movie information
        """
        movie = self.data.iloc[idx]
        
        # Basic movie info
        info = {
            "title": movie['title'],
            "similarity_score": round(score, 3)
        }
        
        # Add additional info if available
        optional_fields = ['genre', 'director', 'year', 'rating', 'runtime', 'cast', 'actors']
        for field in optional_fields:
            if field in movie and pd.notna(movie[field]) and movie[field] != '':
                info[field] = movie[field]
        
        return info
    
    def _clean_text(self, text: str) -> str:
        """
        Clean text for better feature extraction.
        
        Args:
            text (str): Text to clean
            
        Returns:
            str: Cleaned text
        """
        if pd.isna(text) or text == '':
            return ''
        
        # Convert to lowercase
        text = str(text).lower()
        
        # Remove special characters and keep only letters, numbers, and spaces
        text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text)
        
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        return text
    
    def get_model_info(self) -> Dict[str, Any]:
        """
        Get information about the trained model.
        
        Returns:
            dict: Model information
        """
        if not self.is_trained:
            return {"error": "Model not trained"}
        
        return {
            "method": self.method,
            "is_trained": self.is_trained,
            "feature_matrix_shape": self.feature_matrix.shape if self.feature_matrix is not None else None,
            "similarity_matrix_shape": self.similarity_matrix.shape if self.similarity_matrix is not None else None,
            "total_movies": len(self.data) if self.data is not None else 0
        }
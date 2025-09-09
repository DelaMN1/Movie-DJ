"""
Data processing utilities for Movie DJ application.
Handles CSV loading, data cleaning, and preprocessing for ML models.
"""
import pandas as pd
import numpy as np
from typing import Optional, List, Dict, Any
import re

class DataProcessor:
    """
    Handles data preprocessing for movie recommendation system.
    """
    
    def __init__(self):
        """Initialize the data processor."""
        self.data = None
        self.processed_data = None
        
    def load_csv(self, file_path: str) -> bool:
        """
        Load CSV file and perform initial validation.
        
        Args:
            file_path (str): Path to the CSV file
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            self.data = pd.read_csv(file_path)
            return True
        except Exception as e:
            print(f"Error loading CSV: {e}")
            return False
    
    def validate_data(self) -> Dict[str, Any]:
        """
        Validate the loaded data and return validation results.
        
        Returns:
            dict: Validation results with status and messages
        """
        if self.data is None:
            return {"valid": False, "message": "No data loaded"}
        
        # Check for required columns (flexible approach)
        required_columns = ['title']
        missing_columns = [col for col in required_columns if col not in self.data.columns]
        
        if missing_columns:
            return {
                "valid": False, 
                "message": f"Missing required columns: {missing_columns}"
            }
        
        # Check if data is not empty
        if len(self.data) == 0:
            return {"valid": False, "message": "Dataset is empty"}
        
        return {
            "valid": True,
            "message": "Data validation successful",
            "rows": len(self.data),
            "columns": list(self.data.columns)
        }
    
    def preprocess_data(self) -> bool:
        """
        Clean and preprocess the movie data for ML model.
        
        Returns:
            bool: True if successful, False otherwise
        """
        if self.data is None:
            return False
        
        try:
            # Create a copy for processing
            self.processed_data = self.data.copy()
            
            # Clean title column
            self.processed_data['title'] = self.processed_data['title'].fillna('')
            self.processed_data['title'] = self.processed_data['title'].str.strip()
            
            # Handle common movie data columns with flexible approach
            text_columns = []
            
            # Process genre column if it exists
            if 'genre' in self.processed_data.columns:
                self.processed_data['genre'] = self.processed_data['genre'].fillna('')
                self.processed_data['genre'] = self.processed_data['genre'].str.lower()
                text_columns.append('genre')
            
            # Process director column if it exists
            if 'director' in self.processed_data.columns:
                self.processed_data['director'] = self.processed_data['director'].fillna('')
                self.processed_data['director'] = self.processed_data['director'].str.lower()
                text_columns.append('director')
            
            # Process cast/actors column if it exists
            cast_columns = ['cast', 'actors', 'actor', 'starring']
            for col in cast_columns:
                if col in self.processed_data.columns:
                    self.processed_data[col] = self.processed_data[col].fillna('')
                    self.processed_data[col] = self.processed_data[col].str.lower()
                    text_columns.append(col)
                    break
            
            # Process description/plot column if it exists
            desc_columns = ['description', 'plot', 'overview', 'summary']
            for col in desc_columns:
                if col in self.processed_data.columns:
                    self.processed_data[col] = self.processed_data[col].fillna('')
                    self.processed_data[col] = self.processed_data[col].str.lower()
                    text_columns.append(col)
                    break
            
            # Create combined text features for content-based filtering
            if text_columns:
                self.processed_data['combined_features'] = ''
                for col in text_columns:
                    self.processed_data['combined_features'] += self.processed_data[col] + ' '
                self.processed_data['combined_features'] = self.processed_data['combined_features'].str.strip()
            else:
                # If no text columns found, use title as features
                self.processed_data['combined_features'] = self.processed_data['title'].str.lower()
            
            # Remove duplicates based on title
            self.processed_data = self.processed_data.drop_duplicates(subset=['title'])
            self.processed_data = self.processed_data.reset_index(drop=True)
            
            # Handle numerical columns if they exist
            numerical_columns = ['rating', 'year', 'runtime', 'score', 'imdb_rating']
            for col in numerical_columns:
                if col in self.processed_data.columns:
                    self.processed_data[col] = pd.to_numeric(self.processed_data[col], errors='coerce')
                    self.processed_data[col] = self.processed_data[col].fillna(0)
            
            return True
            
        except Exception as e:
            print(f"Error in preprocessing: {e}")
            return False
    
    def get_movie_titles(self) -> List[str]:
        """
        Get list of all movie titles in the dataset.
        
        Returns:
            list: List of movie titles
        """
        if self.processed_data is None:
            return []
        
        return self.processed_data['title'].tolist()
    
    def find_movie_index(self, movie_title: str) -> Optional[int]:
        """
        Find the index of a movie by title (case-insensitive).
        
        Args:
            movie_title (str): Movie title to search for
            
        Returns:
            int or None: Index of the movie if found, None otherwise
        """
        if self.processed_data is None:
            return None
        
        # Try exact match first (case-insensitive)
        mask = self.processed_data['title'].str.lower() == movie_title.lower()
        if mask.any():
            return self.processed_data[mask].index[0]
        
        # Try partial match
        mask = self.processed_data['title'].str.lower().str.contains(movie_title.lower(), na=False)
        if mask.any():
            return self.processed_data[mask].index[0]
        
        return None
    
    def get_data_info(self) -> Dict[str, Any]:
        """
        Get information about the loaded and processed data.
        
        Returns:
            dict: Data information including shape, columns, sample data
        """
        if self.processed_data is None:
            return {"error": "No processed data available"}
        
        return {
            "shape": self.processed_data.shape,
            "columns": list(self.processed_data.columns),
            "sample_movies": self.processed_data['title'].head(5).tolist(),
            "total_movies": len(self.processed_data)
        }
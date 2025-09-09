"""
Models package for Movie DJ application.
Contains all database models for the application.
"""

from ..database import db, Movie, UserSelection, UserWatchedMovie, Recommendation
from .user import User

__all__ = ['User', 'Movie', 'UserSelection', 'UserWatchedMovie', 'Recommendation', 'db']
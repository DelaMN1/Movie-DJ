from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()

def init_db(app):
    """Initialize database with Flask app"""
    db.init_app(app)
    with app.app_context():
        db.create_all()

class Movie(db.Model):
    """Movie model for storing movie information from TMDB"""
    __tablename__ = 'movies'

    id = db.Column(db.Integer, primary_key=True)
    tmdb_id = db.Column(db.Integer, unique=True, nullable=False)
    title = db.Column(db.String(200), nullable=False)
    year = db.Column(db.Integer)
    genre_ids = db.Column(db.Text)  # JSON array of genre IDs
    director = db.Column(db.String(100))
    cast = db.Column(db.Text)  # JSON array of main cast
    poster_url = db.Column(db.String(500))
    backdrop_url = db.Column(db.String(500))
    rating = db.Column(db.Float)
    vote_count = db.Column(db.Integer)
    plot = db.Column(db.Text)
    runtime = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_genre_ids(self, genre_list):
        """Store genre IDs as JSON string"""
        self.genre_ids = json.dumps(genre_list)

    def get_genre_ids(self):
        """Retrieve genre IDs as list"""
        if self.genre_ids:
            return json.loads(self.genre_ids)
        return []

    def set_cast(self, cast_list):
        """Store cast as JSON string"""
        self.cast = json.dumps(cast_list)

    def get_cast(self):
        """Retrieve cast as list"""
        if self.cast:
            return json.loads(self.cast)
        return []

    def to_dict(self):
        return {
            'id': self.id,
            'tmdb_id': self.tmdb_id,
            'title': self.title,
            'year': self.year,
            'genre_ids': self.get_genre_ids(),
            'director': self.director,
            'cast': self.get_cast(),
            'poster_url': self.poster_url,
            'backdrop_url': self.backdrop_url,
            'rating': self.rating,
            'vote_count': self.vote_count,
            'plot': self.plot,
            'runtime': self.runtime,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class UserSelection(db.Model):
    """User's selected movies for recommendations"""
    __tablename__ = 'user_selections'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    movie_id = db.Column(db.Integer, db.ForeignKey('movies.id'), nullable=False)
    selected_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationship to movie
    movie = db.relationship('Movie', backref='user_selections')

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'movie_id': self.movie_id,
            'movie': self.movie.to_dict() if self.movie else None,
            'selected_at': self.selected_at.isoformat()
        }

class UserWatchedMovie(db.Model):
    """User's watched movies tracking"""
    __tablename__ = 'user_watched_movies'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    movie_id = db.Column(db.Integer, db.ForeignKey('movies.id'), nullable=False)
    tmdb_id = db.Column(db.Integer, nullable=False)
    watched_at = db.Column(db.DateTime, default=datetime.utcnow)
    rating = db.Column(db.Float, nullable=True)  # Optional user rating (1-5 stars)
    notes = db.Column(db.Text, nullable=True)    # Optional user notes

    # Unique constraint to prevent duplicate entries
    __table_args__ = (
        db.UniqueConstraint('user_id', 'movie_id', name='unique_user_movie_watched'),
    )

    # Relationships
    user = db.relationship('User', backref='watched_movies')
    movie = db.relationship('Movie', backref='watched_by_users')

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'movie_id': self.movie_id,
            'tmdb_id': self.tmdb_id,
            'watched_at': self.watched_at.isoformat(),
            'rating': self.rating,
            'notes': self.notes,
            'movie': self.movie.to_dict() if self.movie else None
        }

class Recommendation(db.Model):
    """Recommendations shown to users and their feedback"""
    __tablename__ = 'recommendations'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    movie_id = db.Column(db.Integer, db.ForeignKey('movies.id'), nullable=False)
    tmdb_id = db.Column(db.Integer, nullable=True)  # TMDB ID for the movie
    shown_at = db.Column(db.DateTime, default=datetime.utcnow)
    action = db.Column(db.String(20), default='none')  # 'like', 'dislike', 'none'
    ai_commentary = db.Column(db.Text)
    feedback_at = db.Column(db.DateTime, nullable=True)  # When user provided feedback
    source = db.Column(db.String(50), default='TMDB')  # 'TMDB', 'OMDB', 'HYBRID', 'AI', etc.
    confidence_score = db.Column(db.Float, default=0.7)  # Confidence score for the recommendation
    commentary = db.Column(db.Text)  # DJ commentary for the recommendation
    recommendation_reason = db.Column(db.String(200))  # Reason for the recommendation
    created_at = db.Column(db.DateTime, default=datetime.utcnow)  # When recommendation was created

    # Relationship to movie
    movie = db.relationship('Movie', backref='recommendations')

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'movie_id': self.movie_id,
            'tmdb_id': self.tmdb_id,
            'movie': self.movie.to_dict() if self.movie else None,
            'shown_at': self.shown_at.isoformat(),
            'action': self.action,
            'ai_commentary': self.ai_commentary,
            'feedback_at': self.feedback_at.isoformat() if self.feedback_at else None,
            'source': self.source,
            'confidence_score': self.confidence_score,
            'commentary': self.commentary,
            'recommendation_reason': self.recommendation_reason,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
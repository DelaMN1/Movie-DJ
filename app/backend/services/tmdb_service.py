import requests
from flask import current_app
from ..database import db, Movie
import json

class TMDBService:
    """Service class for interacting with TMDB API"""
    
    def __init__(self):
        self.api_key = None
        self.base_url = 'https://api.themoviedb.org/3'
        self.image_base_url = 'https://image.tmdb.org/t/p/w500'
        self.session = requests.Session()
        self._initialized = False
    
    def _ensure_initialized(self):
        """Ensure the service is properly initialized with configuration"""
        # Always try to reinitialize if we're in a Flask context and don't have an API key
        if not self._initialized or (current_app and not self.api_key):
            try:
                # Try to get configuration from Flask app context
                if current_app:
                    self.api_key = current_app.config.get('TMDB_API_KEY')
                    self.base_url = current_app.config.get('TMDB_BASE_URL', 'https://api.themoviedb.org/3')
                    self.image_base_url = current_app.config.get('TMDB_IMAGE_BASE_URL', 'https://image.tmdb.org/t/p/w500')
                    
                    # Log the initialization status
                    if self.api_key:
                        current_app.logger.info(f"TMDB service initialized with API key: {self.api_key[:8]}...")
                    else:
                        current_app.logger.warning("TMDB service initialized without API key from Flask config")
                        
                else:
                    # Fallback to environment variables if not in Flask context
                    import os
                    self.api_key = os.environ.get('TMDB_API_KEY', 'd30d5ced29a8a04c86bbb6f053dd8129')
                    self.base_url = os.environ.get('TMDB_BASE_URL', 'https://api.themoviedb.org/3')
                    self.image_base_url = os.environ.get('TMDB_IMAGE_BASE_URL', 'https://image.tmdb.org/t/p/w500')
                
                # If still no API key, try to load from dotenv
                if not self.api_key:
                    try:
                        from dotenv import load_dotenv
                        load_dotenv()
                        self.api_key = os.environ.get('TMDB_API_KEY', 'd30d5ced29a8a04c86bbb6f053dd8129')
                    except ImportError:
                        pass
                
                # Final fallback - use the default API key
                if not self.api_key:
                    self.api_key = 'd30d5ced29a8a04c86bbb6f053dd8129'
                
                self._initialized = True
                        
            except Exception as e:
                # If we can't access current_app, we'll use defaults
                import os
                self.api_key = os.environ.get('TMDB_API_KEY', 'd30d5ced29a8a04c86bbb6f053dd8129')
                self.base_url = 'https://api.themoviedb.org/3'
                self.image_base_url = 'https://image.tmdb.org/t/p/w500'
                self._initialized = True
        
    def _make_request(self, endpoint, params=None):
        """Make authenticated request to TMDB API"""
        self._ensure_initialized()
        
        if params is None:
            params = {}
        
        if self.api_key:
            params['api_key'] = self.api_key
        
        url = f"{self.base_url}{endpoint}"
        
        try:
            response = self.session.get(url, params=params, timeout=10)
            
            # Handle different HTTP status codes gracefully
            if response.status_code == 404:
                # TMDB resource not found - log and return None
                try:
                    current_app.logger.warning(f"TMDB API 404: {endpoint} not found")
                except:
                    pass
                return None
            elif response.status_code == 401:
                # Unauthorized - API key issue
                try:
                    current_app.logger.error(f"TMDB API 401: Unauthorized - check API key")
                except:
                    pass
                return None
            elif response.status_code == 429:
                # Rate limited
                try:
                    current_app.logger.warning(f"TMDB API 429: Rate limited - too many requests")
                except:
                    pass
                return None
            elif response.status_code >= 500:
                # Server error
                try:
                    current_app.logger.error(f"TMDB API {response.status_code}: Server error")
                except:
                    pass
                return None
            
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.RequestException as e:
            try:
                current_app.logger.error(f"TMDB API request failed: {e}")
            except:
                pass  # If we can't access current_app, just continue
            return None
    
    def get_genres(self):
        """Fetch movie genres from TMDB"""
        data = self._make_request('/genre/movie/list')
        if data and 'genres' in data:
            return data['genres']
        return []
    
    def get_popular_movies(self, limit=20):
        """Fetch popular movies from TMDB"""
        data = self._make_request('/movie/popular', {'page': 1})
        if data and 'results' in data:
            movies = data['results'][:limit]
            return self._format_movie_list(movies)
        return []
    
    def get_top_rated_movies(self, limit=20):
        """Fetch top rated movies from TMDB"""
        data = self._make_request('/movie/top_rated', {'page': 1})
        if data and 'results' in data:
            movies = data['results'][:limit]
            return self._format_movie_list(movies)
        return []
    
    def get_now_playing_movies(self, limit=20):
        """Fetch now playing movies from TMDB"""
        data = self._make_request('/movie/now_playing', {'page': 1})
        if data and 'results' in data:
            movies = data['results'][:limit]
            return self._format_movie_list(movies)
        return []
    
    def _format_movie_list(self, movies):
        """Format movie list for consistency"""
        formatted_movies = []
        for movie in movies:
            formatted_movie = {
                'id': movie.get('id'),
                'title': movie.get('title'),
                'overview': movie.get('overview'),
                'release_date': movie.get('release_date'),
                'vote_average': movie.get('vote_average'),
                'vote_count': movie.get('vote_count'),
                'popularity': movie.get('popularity'),
                'poster_path': movie.get('poster_path'),
                'backdrop_path': movie.get('backdrop_path'),
                'genre_ids': movie.get('genre_ids', []),
                'poster_url': f"{self.image_base_url}{movie.get('poster_path')}" if movie.get('poster_path') else None,
                'backdrop_url': f"https://image.tmdb.org/t/p/original{movie.get('backdrop_path')}" if movie.get('backdrop_path') else None
            }
            formatted_movies.append(formatted_movie)
        return formatted_movies
    
    def get_all_genre_images(self):
        """Get all genres with representative images from popular movies"""
        try:
            genres = self.get_genres()
            genre_data = {}
            
            for genre in genres:
                genre_key = genre['name'].lower().replace(' ', '-').replace('&', 'and').replace('science fiction', 'sci-fi')
                
                # Get a popular movie from this genre to use its poster as the genre image
                representative_image = self._get_genre_representative_image(genre['id'])
                
                genre_data[genre_key] = {
                    'id': genre['id'],
                    'name': genre['name'],
                    'image_url': representative_image,
                    'display_name': genre['name']
                }
            
            return genre_data
        except Exception as e:
            try:
                current_app.logger.error(f"Error fetching genre images: {e}")
            except:
                pass  # If we can't access current_app, just continue
            return {}
    
    def _get_genre_representative_image(self, genre_id):
        """Get a representative poster image for a genre with iconic movies"""
        try:
            import random
            
            # Define iconic movies for specific genres with their TMDB IDs for more reliable results
            iconic_movies_by_genre = {
                28: [  # Action
                    {'title': 'John Wick', 'tmdb_id': 245891},
                    {'title': 'Mad Max: Fury Road', 'tmdb_id': 76341},
                    {'title': 'The Dark Knight', 'tmdb_id': 155},
                    {'title': 'Mission: Impossible - Fallout', 'tmdb_id': 353081},
                    {'title': 'Die Hard', 'tmdb_id': 562},
                    {'title': 'The Matrix', 'tmdb_id': 603},
                    {'title': 'Terminator 2: Judgment Day', 'tmdb_id': 280},
                    {'title': 'Raiders of the Lost Ark', 'tmdb_id': 85}
                ],
                27: [  # Horror
                    {'title': 'The Conjuring', 'tmdb_id': 138843},
                    {'title': 'Hereditary', 'tmdb_id': 493922},
                    {'title': 'A Quiet Place', 'tmdb_id': 383498},
                    {'title': 'Get Out', 'tmdb_id': 419430},
                    {'title': 'The Shining', 'tmdb_id': 694},
                    {'title': 'Halloween', 'tmdb_id': 948},
                    {'title': 'The Exorcist', 'tmdb_id': 9552},
                    {'title': 'Alien', 'tmdb_id': 348}
                ],
                35: [  # Comedy
                    {'title': 'Deadpool', 'tmdb_id': 293660},
                    {'title': 'The Grand Budapest Hotel', 'tmdb_id': 120467},
                    {'title': 'Superbad', 'tmdb_id': 8363},
                    {'title': 'Knives Out', 'tmdb_id': 546554},
                    {'title': 'The Hangover', 'tmdb_id': 18785},
                    {'title': 'Bridesmaids', 'tmdb_id': 59967},
                    {'title': 'Shaun of the Dead', 'tmdb_id': 747},
                    {'title': 'The Big Lebowski', 'tmdb_id': 115}
                ],
                18: [  # Drama
                    {'title': 'The Shawshank Redemption', 'tmdb_id': 278},
                    {'title': 'Forrest Gump', 'tmdb_id': 13},
                    {'title': 'The Godfather', 'tmdb_id': 238},
                    {'title': 'Parasite', 'tmdb_id': 496243},
                    {'title': 'Pulp Fiction', 'tmdb_id': 680},
                    {'title': 'Fight Club', 'tmdb_id': 550},
                    {'title': 'Goodfellas', 'tmdb_id': 769},
                    {'title': 'The Silence of the Lambs', 'tmdb_id': 274}
                ],
                878: [  # Science Fiction
                    {'title': 'Blade Runner 2049', 'tmdb_id': 335983},
                    {'title': 'Interstellar', 'tmdb_id': 157336},
                    {'title': 'The Matrix', 'tmdb_id': 603},
                    {'title': 'Dune', 'tmdb_id': 438631},
                    {'title': 'Arrival', 'tmdb_id': 329865},
                    {'title': 'Ex Machina', 'tmdb_id': 264660},
                    {'title': 'Her', 'tmdb_id': 152601},
                    {'title': 'Inception', 'tmdb_id': 27205}
                ],
                53: [  # Thriller
                    {'title': 'Gone Girl', 'tmdb_id': 210577},
                    {'title': 'Zodiac', 'tmdb_id': 1949},
                    {'title': 'Prisoners', 'tmdb_id': 146233},
                    {'title': 'Shutter Island', 'tmdb_id': 11324},
                    {'title': 'Se7en', 'tmdb_id': 807},
                    {'title': 'The Usual Suspects', 'tmdb_id': 629},
                    {'title': 'Memento', 'tmdb_id': 77},
                    {'title': 'The Sixth Sense', 'tmdb_id': 745}
                ],
                10749: [  # Romance
                    {'title': 'The Notebook', 'tmdb_id': 11036},
                    {'title': 'La La Land', 'tmdb_id': 313369},
                    {'title': 'Pride and Prejudice', 'tmdb_id': 4348},
                    {'title': 'Titanic', 'tmdb_id': 597},
                    {'title': 'Eternal Sunshine of the Spotless Mind', 'tmdb_id': 38},
                    {'title': 'Before Sunrise', 'tmdb_id': 76},
                    {'title': 'Casablanca', 'tmdb_id': 289},
                    {'title': '500 Days of Summer', 'tmdb_id': 301}
                ],
                16: [  # Animation
                    {'title': 'Spider-Man: Into the Spider-Verse', 'tmdb_id': 324857},
                    {'title': 'Your Name', 'tmdb_id': 372058},
                    {'title': 'Spirited Away', 'tmdb_id': 129},
                    {'title': 'Coco', 'tmdb_id': 354912},
                    {'title': 'Toy Story', 'tmdb_id': 862},
                    {'title': 'The Lion King', 'tmdb_id': 420818},
                    {'title': 'Up', 'tmdb_id': 14160},
                    {'title': 'Wall-E', 'tmdb_id': 10681}
                ],
                14: [  # Fantasy
                    {'title': 'The Lord of the Rings: The Fellowship of the Ring', 'tmdb_id': 120},
                    {'title': 'Harry Potter and the Sorcerer\'s Stone', 'tmdb_id': 671},
                    {'title': 'Pan\'s Labyrinth', 'tmdb_id': 1417},
                    {'title': 'The Shape of Water', 'tmdb_id': 399055},
                    {'title': 'The Princess Bride', 'tmdb_id': 2493},
                    {'title': 'Labyrinth', 'tmdb_id': 13597},
                    {'title': 'The NeverEnding Story', 'tmdb_id': 841},
                    {'title': 'Stardust', 'tmdb_id': 2270}
                ],
                80: [  # Crime
                    {'title': 'Goodfellas', 'tmdb_id': 769},
                    {'title': 'Pulp Fiction', 'tmdb_id': 680},
                    {'title': 'The Departed', 'tmdb_id': 1422},
                    {'title': 'Scarface', 'tmdb_id': 111},
                    {'title': 'The Godfather', 'tmdb_id': 238},
                    {'title': 'Reservoir Dogs', 'tmdb_id': 500},
                    {'title': 'Heat', 'tmdb_id': 949},
                    {'title': 'The Usual Suspects', 'tmdb_id': 629}
                ],
                12: [  # Adventure
                    {'title': 'Indiana Jones and the Raiders of the Lost Ark', 'tmdb_id': 85},
                    {'title': 'Pirates of the Caribbean: The Curse of the Black Pearl', 'tmdb_id': 22},
                    {'title': 'Jurassic Park', 'tmdb_id': 329},
                    {'title': 'Avatar', 'tmdb_id': 19995},
                    {'title': 'The Goonies', 'tmdb_id': 9340},
                    {'title': 'The Mummy', 'tmdb_id': 564},
                    {'title': 'National Treasure', 'tmdb_id': 2059},
                    {'title': 'The Princess Bride', 'tmdb_id': 2493}
                ],
                9648: [  # Mystery
                    {'title': 'Knives Out', 'tmdb_id': 546554},
                    {'title': 'The Sixth Sense', 'tmdb_id': 745},
                    {'title': 'Shutter Island', 'tmdb_id': 11324},
                    {'title': 'Gone Girl', 'tmdb_id': 210577},
                    {'title': 'The Usual Suspects', 'tmdb_id': 629},
                    {'title': 'Memento', 'tmdb_id': 77},
                    {'title': 'The Prestige', 'tmdb_id': 1124},
                    {'title': 'Inception', 'tmdb_id': 27205}
                ],
                10752: [  # War
                    {'title': 'Saving Private Ryan', 'tmdb_id': 857},
                    {'title': '1917', 'tmdb_id': 530915},
                    {'title': 'Dunkirk', 'tmdb_id': 374720},
                    {'title': 'Hacksaw Ridge', 'tmdb_id': 296098},
                    {'title': 'Apocalypse Now', 'tmdb_id': 28},
                    {'title': 'Full Metal Jacket', 'tmdb_id': 600},
                    {'title': 'Platoon', 'tmdb_id': 792},
                    {'title': 'The Hurt Locker', 'tmdb_id': 12162}
                ],
                99: [  # Documentary
                    {'title': 'Free Solo', 'tmdb_id': 515042},
                    {'title': 'Won\'t You Be My Neighbor?', 'tmdb_id': 489999},
                    {'title': 'March of the Penguins', 'tmdb_id': 1934},
                    {'title': 'Planet Earth', 'tmdb_id': 257},
                    {'title': 'The Act of Killing', 'tmdb_id': 168672},
                    {'title': 'Man on Wire', 'tmdb_id': 12536},
                    {'title': 'Bowling for Columbine', 'tmdb_id': 1091},
                    {'title': 'An Inconvenient Truth', 'tmdb_id': 1422}
                ],
                10402: [  # Music
                    {'title': 'La La Land', 'tmdb_id': 313369},
                    {'title': 'The Greatest Showman', 'tmdb_id': 316029},
                    {'title': 'Mamma Mia!', 'tmdb_id': 11631},
                    {'title': 'Chicago', 'tmdb_id': 105},
                    {'title': 'Bohemian Rhapsody', 'tmdb_id': 424694},
                    {'title': 'A Star Is Born', 'tmdb_id': 332562},
                    {'title': 'Rocketman', 'tmdb_id': 504608},
                    {'title': 'The Sound of Music', 'tmdb_id': 15121}
                ],
                36: [  # History
                    {'title': 'The Godfather', 'tmdb_id': 238},
                    {'title': 'Casablanca', 'tmdb_id': 289},
                    {'title': 'Lawrence of Arabia', 'tmdb_id': 947},
                    {'title': 'Gone with the Wind', 'tmdb_id': 770},
                    {'title': 'Schindler\'s List', 'tmdb_id': 424},
                    {'title': 'The Pianist', 'tmdb_id': 423},
                    {'title': '12 Years a Slave', 'tmdb_id': 76203},
                    {'title': 'The King\'s Speech', 'tmdb_id': 45269}
                ],
                10770: [  # TV Movie
                    {'title': 'Black Mirror: Bandersnatch', 'tmdb_id': 420809},
                    {'title': 'The Crown', 'tmdb_id': 65494},
                    {'title': 'Stranger Things', 'tmdb_id': 66732},
                    {'title': 'Breaking Bad', 'tmdb_id': 1396},
                    {'title': 'Game of Thrones', 'tmdb_id': 1399},
                    {'title': 'The Mandalorian', 'tmdb_id': 82856},
                    {'title': 'The Witcher', 'tmdb_id': 71912},
                    {'title': 'The Queen\'s Gambit', 'tmdb_id': 87739}
                ],
                10751: [  # Family
                    {'title': 'The Incredibles', 'tmdb_id': 9806},
                    {'title': 'Finding Nemo', 'tmdb_id': 12},
                    {'title': 'Toy Story', 'tmdb_id': 862},
                    {'title': 'Frozen', 'tmdb_id': 109445},
                    {'title': 'The Lion King', 'tmdb_id': 420818},
                    {'title': 'Up', 'tmdb_id': 14160},
                    {'title': 'Inside Out', 'tmdb_id': 150540},
                    {'title': 'Zootopia', 'tmdb_id': 269149}
                ]
            }
            
            # Try to find an iconic movie for this genre first
            if genre_id in iconic_movies_by_genre:
                # Randomly shuffle the movies for this genre
                movies = iconic_movies_by_genre[genre_id].copy()
                random.shuffle(movies)
                
                # Try each movie in random order until we find one with a poster
                for movie in movies:
                    # First try with TMDB ID for more reliable results
                    if 'tmdb_id' in movie:
                        poster_url = self._get_movie_poster_by_id(movie['tmdb_id'])
                        if poster_url:
                            return poster_url
                    
                    # Fallback to search by title
                    poster_url = self._search_movie_poster(movie['title'], genre_id)
                    if poster_url:
                        return poster_url
            
            # Fallback to popular movies from this genre
            params = {
                'with_genres': genre_id,
                'sort_by': 'vote_average.desc',
                'page': random.randint(1, 3),  # Random page for variety
                'vote_count.gte': 1000,
                'vote_average.gte': 7.0
            }
            
            data = self._make_request('/discover/movie', params)
            if data and 'results' in data and len(data['results']) > 0:
                # Randomly select from the first few movies
                movies_to_try = data['results'][:5]
                random.shuffle(movies_to_try)
                
                for movie in movies_to_try:
                    poster_path = movie.get('poster_path')
                    if poster_path:
                        return self._build_image_url(poster_path)
            
            # Final fallback - just get any popular movie from the genre
            params['vote_count.gte'] = 100
            params['vote_average.gte'] = 6.0
            params['sort_by'] = 'popularity.desc'
            params['page'] = random.randint(1, 2)
            
            data = self._make_request('/discover/movie', params)
            if data and 'results' in data and len(data['results']) > 0:
                movie = data['results'][0]
                poster_path = movie.get('poster_path')
                if poster_path:
                    return self._build_image_url(poster_path)
            
            return None
        except Exception as e:
            try:
                current_app.logger.error(f"Error getting genre representative image for genre {genre_id}: {e}")
            except:
                pass
            return None
    
    def _get_movie_poster_by_id(self, tmdb_id):
        """Get movie poster by TMDB ID"""
        try:
            movie_data = self._make_request(f'/movie/{tmdb_id}')
            if movie_data and movie_data.get('poster_path'):
                return self._build_image_url(movie_data['poster_path'])
            return None
        except Exception as e:
            return None
    
    def _search_movie_poster(self, movie_title, genre_id):
        """Search for a specific movie and return its poster if it matches the genre"""
        try:
            params = {
                'query': movie_title,
                'page': 1
            }
            
            data = self._make_request('/search/movie', params)
            if data and 'results' in data:
                for movie in data['results']:
                    # Check if the movie belongs to the target genre
                    movie_genres = movie.get('genre_ids', [])
                    if genre_id in movie_genres and movie.get('poster_path'):
                        return self._build_image_url(movie['poster_path'])
            
            return None
        except Exception as e:
            return None
    
    def get_popular_movies_by_genre(self, genre_id, page=1, limit=25):
        """Get popular movies for a specific genre"""
        params = {
            'with_genres': genre_id,
            'sort_by': 'popularity.desc',
            'page': page,
            'vote_count.gte': 100  # Filter for movies with reasonable vote counts
        }
        
        data = self._make_request('/discover/movie', params)
        
        # Debug logging
        try:
            current_app.logger.info(f"TMDB discover/movie response for genre {genre_id}: {data}")
            if data and 'results' in data:
                current_app.logger.info(f"First movie in results: {data['results'][0] if data['results'] else 'No movies'}")
        except:
            pass
        
        if data and 'results' in data:
            movies = data['results'][:limit]
            formatted_movies = []
            
            for movie in movies:
                try:
                    formatted_movie = self._format_movie_data(movie)
                    # Only include movies with essential data
                    if formatted_movie['title'] and formatted_movie['tmdb_id']:
                        formatted_movies.append(formatted_movie)
                except Exception as e:
                    # Skip movies that can't be formatted properly
                    try:
                        current_app.logger.warning(f"Failed to format movie {movie.get('id', 'unknown')}: {e}")
                    except:
                        pass
                    continue
            
            return formatted_movies
        return []
    
    def get_movie_details(self, tmdb_id):
        """Get detailed information for a specific movie"""
        # Get basic movie details
        movie_data = self._make_request(f'/movie/{tmdb_id}')
        if not movie_data:
            return None
        
        # Get credits (cast and crew)
        credits_data = self._make_request(f'/movie/{tmdb_id}/credits')
        
        # Combine and format data
        return self._format_detailed_movie_data(movie_data, credits_data)
    
    def search_movies(self, query, limit=20):
        """
        Search for movies by title
        
        Args:
            query (str): Search query
            limit (int): Maximum number of results to return
            
        Returns:
            dict: Search results with movies list
        """
        try:
            endpoint = '/search/movie'
            params = {
                'query': query,
                'page': 1,
                'include_adult': False
            }
            
            response = self._make_request(endpoint, params)
            
            if response and 'results' in response:
                # Limit results and format them
                movies = response['results'][:limit]
                formatted_movies = [self._format_movie_data(movie) for movie in movies]
                
                return {
                    'success': True,
                    'results': formatted_movies,
                    'total_results': response.get('total_results', 0)
                }
            else:
                return {
                    'success': False,
                    'results': [],
                    'total_results': 0
                }
                
        except Exception as e:
            try:
                current_app.logger.error(f"Error searching movies: {e}")
            except:
                pass
            return {
                'success': False,
                'results': [],
                'total_results': 0
            }

    def discover_movies(self, with_genres=None, sort_by='popularity.desc', page=1, limit=20):
        """
        Discover movies with various filters
        
        Args:
            with_genres (str): Comma-separated genre IDs
            sort_by (str): Sort option (popularity.desc, vote_average.desc, etc.)
            page (int): Page number
            limit (int): Maximum number of results to return
            
        Returns:
            dict: Discovered movies with results list
        """
        try:
            endpoint = '/discover/movie'
            params = {
                'sort_by': sort_by,
                'page': page,
                'include_adult': False,
                'include_video': False,
                'language': 'en-US'
            }
            
            if with_genres:
                params['with_genres'] = with_genres
            
            response = self._make_request(endpoint, params)
            
            if response and 'results' in response:
                # Limit results and format them
                movies = response['results'][:limit]
                formatted_movies = [self._format_movie_data(movie) for movie in movies]
                
                return {
                    'success': True,
                    'results': formatted_movies,
                    'total_results': response.get('total_results', 0),
                    'total_pages': response.get('total_pages', 0)
                }
            else:
                return {
                    'success': False,
                    'results': [],
                    'total_results': 0,
                    'total_pages': 0
                }
                
        except Exception as e:
            try:
                current_app.logger.error(f"Error discovering movies: {e}")
            except:
                pass
            return {
                'success': False,
                'results': [],
                'total_results': 0,
                'total_pages': 0
            }

    def get_similar_movies(self, movie_id, limit=20):
        """
        Get movies similar to a specific movie
        
        Args:
            movie_id (int): TMDB movie ID
            limit (int): Maximum number of results to return
            
        Returns:
            dict: Similar movies with results list
        """
        try:
            endpoint = f'/movie/{movie_id}/similar'
            params = {
                'page': 1,
                'language': 'en-US'
            }
            
            response = self._make_request(endpoint, params)
            
            if response and 'results' in response:
                # Limit results and format them
                movies = response['results'][:limit]
                formatted_movies = [self._format_movie_data(movie) for movie in movies]
                
                return {
                    'success': True,
                    'results': formatted_movies,
                    'total_results': response.get('total_results', 0)
                }
            else:
                return {
                    'success': False,
                    'results': [],
                    'total_results': 0
                }
                
        except Exception as e:
            try:
                current_app.logger.error(f"Error getting similar movies: {e}")
            except:
                pass
            return {
                'success': False,
                'results': [],
                'total_results': 0
            }
    
    def _format_movie_data(self, movie_data):
        """Format movie data from TMDB API response"""
        try:
            # Debug logging to see what data we're getting
            try:
                # Avoid logging the full movie data to prevent encoding issues
                current_app.logger.info(f"Processing movie: {movie_data.get('title', 'Unknown')} (ID: {movie_data.get('id')})")
                current_app.logger.info(f"Genre IDs from API: {movie_data.get('genre_ids')}")
            except:
                pass  # Don't fail if we can't log
            
            return {
                'tmdb_id': movie_data.get('id'),
                'title': movie_data.get('title', 'Unknown Title'),
                'year': self._extract_year(movie_data.get('release_date')),
                'genre_ids': movie_data.get('genre_ids', []),
                'poster_url': self._build_image_url(movie_data.get('poster_path')),
                'backdrop_url': self._build_image_url(movie_data.get('backdrop_path')),
                'rating': float(movie_data.get('vote_average', 0)) if movie_data.get('vote_average') else 0,
                'vote_count': int(movie_data.get('vote_count', 0)) if movie_data.get('vote_count') else 0,
                'plot': movie_data.get('overview', 'No plot available.'),
                'popularity': float(movie_data.get('popularity', 0)) if movie_data.get('popularity') else 0
            }
        except Exception as e:
            # Return a minimal movie object if formatting fails
            try:
                current_app.logger.warning(f"Error formatting movie data: {e}")
            except:
                pass
            return {
                'tmdb_id': movie_data.get('id'),
                'title': movie_data.get('title', 'Unknown Title'),
                'year': None,
                'genre_ids': [],
                'poster_url': None,
                'backdrop_url': None,
                'rating': 0,
                'vote_count': 0,
                'plot': 'No plot available.',
                'popularity': 0
            }
    
    def _format_detailed_movie_data(self, movie_data, credits_data):
        """Format detailed movie data including cast and crew"""
        # Extract director from crew
        director = ''
        if credits_data and 'crew' in credits_data:
            directors = [person['name'] for person in credits_data['crew'] 
                        if person['job'] == 'Director']
            director = directors[0] if directors else ''
        
        # Extract main cast
        cast = []
        if credits_data and 'cast' in credits_data:
            cast = [person['name'] for person in credits_data['cast'][:5]]  # Top 5 cast members
        
        base_data = self._format_movie_data(movie_data)
        base_data.update({
            'director': director,
            'cast': cast,
            'runtime': movie_data.get('runtime', 0),
            'budget': movie_data.get('budget', 0),
            'revenue': movie_data.get('revenue', 0)
        })
        
        return base_data
    
    def _extract_year(self, release_date):
        """Extract year from release date string"""
        if release_date:
            try:
                return int(release_date.split('-')[0])
            except (ValueError, IndexError):
                pass
        return None
    
    def _build_image_url(self, image_path):
        """Build full image URL from TMDB image path"""
        if image_path:
            return f"{self.image_base_url}{image_path}"
        return None
    
    def save_movie_to_db(self, movie_data):
        """Save movie data to database"""
        try:
            # Check if movie already exists
            existing_movie = Movie.query.filter_by(tmdb_id=movie_data['tmdb_id']).first()
            if existing_movie:
                return existing_movie
            
            # Create new movie
            movie = Movie(
                tmdb_id=movie_data['tmdb_id'],
                title=movie_data['title'],
                year=movie_data.get('year'),
                director=movie_data.get('director', ''),
                poster_url=movie_data.get('poster_url'),
                backdrop_url=movie_data.get('backdrop_url'),
                rating=movie_data.get('rating', 0),
                vote_count=movie_data.get('vote_count', 0),
                plot=movie_data.get('plot', ''),
                runtime=movie_data.get('runtime', 0)
            )
            
            # Set JSON fields
            movie.set_genre_ids(movie_data.get('genre_ids', []))
            movie.set_cast(movie_data.get('cast', []))
            
            db.session.add(movie)
            db.session.commit()
            
            return movie
            
        except Exception as e:
            try:
                current_app.logger.error(f"Error saving movie to database: {e}")
            except:
                pass  # If we can't access current_app, just continue
            db.session.rollback()
            return None

# Singleton instance
tmdb_service = TMDBService()

def get_tmdb_service():
    """Get the singleton TMDB service instance"""
    # Force reinitialization if we're in a Flask context
    if current_app:
        tmdb_service._initialized = False
        tmdb_service._ensure_initialized()
    return tmdb_service
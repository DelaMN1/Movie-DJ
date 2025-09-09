"""
Sample movie data for Movie DJ application.
Contains hardcoded movie dataset for testing and demonstration.
"""
import pandas as pd

def get_sample_movies():
    """
    Get sample movie dataset for testing.
    
    Returns:
        pd.DataFrame: Sample movie data
    """
    movies_data = [
        {
            "title": "The Dark Knight",
            "genre": "Action|Crime|Drama",
            "director": "Christopher Nolan",
            "year": 2008,
            "rating": 9.0,
            "cast": "Christian Bale|Heath Ledger|Aaron Eckhart",
            "description": "Batman raises the stakes in his war on crime with the help of Lt. Jim Gordon and Harvey Dent."
        },
        {
            "title": "Inception",
            "genre": "Action|Sci-Fi|Thriller",
            "director": "Christopher Nolan",
            "year": 2010,
            "rating": 8.8,
            "cast": "Leonardo DiCaprio|Marion Cotillard|Ellen Page",
            "description": "A thief who steals corporate secrets through dream-sharing technology is given the inverse task of planting an idea."
        },
        {
            "title": "The Matrix",
            "genre": "Action|Sci-Fi",
            "director": "Lana Wachowski|Lilly Wachowski",
            "year": 1999,
            "rating": 8.7,
            "cast": "Keanu Reeves|Laurence Fishburne|Carrie-Anne Moss",
            "description": "A computer programmer discovers that reality as he knows it is a simulation controlled by machines."
        },
        {
            "title": "Pulp Fiction",
            "genre": "Crime|Drama",
            "director": "Quentin Tarantino",
            "year": 1994,
            "rating": 8.9,
            "cast": "John Travolta|Uma Thurman|Samuel L. Jackson",
            "description": "The lives of two mob hitmen, a boxer, and a pair of diner bandits intertwine in four tales of violence and redemption."
        },
        {
            "title": "The Godfather",
            "genre": "Crime|Drama",
            "director": "Francis Ford Coppola",
            "year": 1972,
            "rating": 9.2,
            "cast": "Marlon Brando|Al Pacino|James Caan",
            "description": "The aging patriarch of an organized crime dynasty transfers control to his reluctant son."
        },
        {
            "title": "Interstellar",
            "genre": "Adventure|Drama|Sci-Fi",
            "director": "Christopher Nolan",
            "year": 2014,
            "rating": 8.6,
            "cast": "Matthew McConaughey|Anne Hathaway|Jessica Chastain",
            "description": "A team of explorers travel through a wormhole in space in an attempt to ensure humanity's survival."
        },
        {
            "title": "The Shawshank Redemption",
            "genre": "Drama",
            "director": "Frank Darabont",
            "year": 1994,
            "rating": 9.3,
            "cast": "Tim Robbins|Morgan Freeman|Bob Gunton",
            "description": "Two imprisoned men bond over a number of years, finding solace and eventual redemption through acts of common decency."
        },
        {
            "title": "Goodfellas",
            "genre": "Biography|Crime|Drama",
            "director": "Martin Scorsese",
            "year": 1990,
            "rating": 8.7,
            "cast": "Robert De Niro|Ray Liotta|Joe Pesci",
            "description": "The story of Henry Hill and his life in the mob, covering his relationship with his wife Karen Hill and his mob partners."
        },
        {
            "title": "Fight Club",
            "genre": "Drama",
            "director": "David Fincher",
            "year": 1999,
            "rating": 8.8,
            "cast": "Brad Pitt|Edward Norton|Helena Bonham Carter",
            "description": "An insomniac office worker and a devil-may-care soapmaker form an underground fight club."
        },
        {
            "title": "Forrest Gump",
            "genre": "Drama|Romance",
            "director": "Robert Zemeckis",
            "year": 1994,
            "rating": 8.8,
            "cast": "Tom Hanks|Robin Wright|Gary Sinise",
            "description": "The presidencies of Kennedy and Johnson through the eyes of an Alabama man with an IQ of 75."
        },
        {
            "title": "The Lord of the Rings: The Return of the King",
            "genre": "Action|Adventure|Drama",
            "director": "Peter Jackson",
            "year": 2003,
            "rating": 8.9,
            "cast": "Elijah Wood|Viggo Mortensen|Ian McKellen",
            "description": "Gandalf and Aragorn lead the World of Men against Sauron's army to draw his gaze from Frodo and Sam."
        },
        {
            "title": "Star Wars: Episode IV - A New Hope",
            "genre": "Action|Adventure|Fantasy",
            "director": "George Lucas",
            "year": 1977,
            "rating": 8.6,
            "cast": "Mark Hamill|Harrison Ford|Carrie Fisher",
            "description": "Luke Skywalker joins forces with a Jedi Knight, a cocky pilot, and a droid duo to save the galaxy."
        },
        {
            "title": "The Avengers",
            "genre": "Action|Adventure|Sci-Fi",
            "director": "Joss Whedon",
            "year": 2012,
            "rating": 8.0,
            "cast": "Robert Downey Jr.|Chris Evans|Scarlett Johansson",
            "description": "Earth's mightiest heroes must come together to stop Loki and his alien army from enslaving humanity."
        },
        {
            "title": "Titanic",
            "genre": "Drama|Romance",
            "director": "James Cameron",
            "year": 1997,
            "rating": 7.8,
            "cast": "Leonardo DiCaprio|Kate Winslet|Billy Zane",
            "description": "A seventeen-year-old aristocrat falls in love with a kind but poor artist aboard the luxurious, ill-fated R.M.S. Titanic."
        },
        {
            "title": "Jurassic Park",
            "genre": "Action|Adventure|Sci-Fi",
            "director": "Steven Spielberg",
            "year": 1993,
            "rating": 8.1,
            "cast": "Sam Neill|Laura Dern|Jeff Goldblum",
            "description": "A pragmatic paleontologist visiting an almost complete theme park is tasked with protecting a couple of kids."
        },
        {
            "title": "Avatar",
            "genre": "Action|Adventure|Fantasy",
            "director": "James Cameron",
            "year": 2009,
            "rating": 7.8,
            "cast": "Sam Worthington|Zoe Saldana|Sigourney Weaver",
            "description": "A paraplegic Marine dispatched to the moon Pandora on a unique mission becomes torn between following orders."
        },
        {
            "title": "The Terminator",
            "genre": "Action|Sci-Fi",
            "director": "James Cameron",
            "year": 1984,
            "rating": 8.0,
            "cast": "Arnold Schwarzenegger|Linda Hamilton|Michael Biehn",
            "description": "A human soldier is sent from 2029 to 1984 to stop an almost indestructible cyborg killing machine."
        },
        {
            "title": "Casablanca",
            "genre": "Drama|Romance|War",
            "director": "Michael Curtiz",
            "year": 1942,
            "rating": 8.5,
            "cast": "Humphrey Bogart|Ingrid Bergman|Paul Henreid",
            "description": "A cynical American expatriate struggles to decide whether or not he should help his former lover and her fugitive husband."
        },
        {
            "title": "Django Unchained",
            "genre": "Drama|Western",
            "director": "Quentin Tarantino",
            "year": 2012,
            "rating": 8.4,
            "cast": "Jamie Foxx|Christoph Waltz|Leonardo DiCaprio",
            "description": "With the help of a German bounty hunter, a freed slave sets out to rescue his wife from a brutal Mississippi plantation owner."
        },
        {
            "title": "Mad Max: Fury Road",
            "genre": "Action|Adventure|Sci-Fi",
            "director": "George Miller",
            "year": 2015,
            "rating": 8.1,
            "cast": "Tom Hardy|Charlize Theron|Nicholas Hoult",
            "description": "In a post-apocalyptic wasteland, a woman rebels against a tyrannical ruler in search for her homeland."
        }
    ]
    
    return pd.DataFrame(movies_data)

def load_sample_data():
    """
    Load and return processed sample movie data.
    
    Returns:
        tuple: (DataProcessor instance, MovieRecommendationEngine instance)
    """
    from .data_processor import DataProcessor
    from .ml_engine import MovieRecommendationEngine
    
    # Create sample dataset
    sample_df = get_sample_movies()
    
    # Initialize data processor
    data_processor = DataProcessor()
    data_processor.data = sample_df
    
    # Preprocess the data
    if data_processor.preprocess_data():
        # Initialize and train ML engine
        ml_engine = MovieRecommendationEngine(method='tfidf')
        
        if ml_engine.prepare_features(data_processor.processed_data):
            if ml_engine.train_model():
                return data_processor, ml_engine
    
    return None, None
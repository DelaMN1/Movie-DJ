# Movie DJ 🎬

An AI-powered movie recommendation web application built with Flask and TailwindCSS. Upload your movie dataset and get intelligent recommendations using machine learning algorithms.

## Features

- 📁 **CSV Upload**: Upload movie datasets in CSV format
- 🤖 **ML-Powered Recommendations**: Content-based filtering using TF-IDF and cosine similarity
- 🎨 **Modern UI**: Clean, responsive interface built with TailwindCSS
- 🔍 **Smart Search**: Autocomplete and fuzzy matching for movie titles
- 📊 **Dataset Analysis**: Automatic data preprocessing and validation
- ⚡ **Fast Processing**: Efficient similarity computation and caching

## Quick Start

### Prerequisites

- Python 3.8 or higher
- Node.js (for TailwindCSS compilation)

### Installation

1. **Clone or download the project**
   ```bash
   cd Movie_DJ_app
   ```

2. **Create virtual environment**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate  # Windows
   # or
   source .venv/bin/activate  # macOS/Linux
   ```

3. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Install Node.js dependencies**
   ```bash
   npm install
   ```

5. **Build CSS (optional - for development)**
   ```bash
   npm run build-css
   ```

6. **Run the application**
   ```bash
   python run.py
   ```

7. **Open your browser**
   Navigate to `http://127.0.0.1:5000`

## Usage

### 1. Upload Dataset
- Click "Choose CSV File" and select your movie dataset
- Supported columns: title (required), genre, director, cast, year, rating, etc.
- The system will automatically detect and process available columns

### 2. Get Recommendations
- Enter a movie title from your dataset (autocomplete available)
- Or leave empty for random recommendations
- Choose the number of recommendations (5-20)
- Click "Get Recommendations"

### 3. View Results
- See similarity scores and movie details
- Movies are ranked by content similarity
- Additional metadata displayed when available

## Dataset Format

Your CSV file should include at least a 'title' column. Additional columns enhance recommendations:

```csv
title,genre,director,year,rating,cast
The Dark Knight,Action|Crime|Drama,Christopher Nolan,2008,9.0,Christian Bale|Heath Ledger
Inception,Action|Sci-Fi|Thriller,Christopher Nolan,2010,8.8,Leonardo DiCaprio|Marion Cotillard
...
```

### Supported Columns
- `title` - Movie title (required)
- `genre` - Movie genres (pipe-separated recommended)
- `director` - Director name
- `cast` / `actors` - Cast members
- `year` - Release year
- `rating` / `imdb_rating` - Movie rating
- `description` / `plot` / `overview` - Movie description
- `runtime` - Movie duration

## Technical Details

### Architecture
- **Backend**: Flask with modular blueprint structure
- **ML Engine**: Scikit-learn (TF-IDF, cosine similarity)
- **Frontend**: Vanilla JavaScript with TailwindCSS
- **Data Processing**: Pandas for CSV handling and preprocessing

### Project Structure
```
Movie_DJ_app/
├── app/
│   ├── backend/
│   │   ├── models/          # Data models (future use)
│   │   ├── routes/          # Flask route blueprints
│   │   ├── utils/           # ML and data processing utilities
│   │   ├── __init__.py      # App factory
│   │   └── config.py        # Configuration settings
│   ├── static/
│   │   ├── css/             # TailwindCSS input/output
│   │   └── js/              # Frontend JavaScript
│   ├── templates/           # Jinja2 HTML templates
│   └── main.py              # Flask app creation and running
├── run.py                   # Application entry point
├── requirements.txt         # Python dependencies
├── package.json            # Node.js dependencies
├── tailwind.config.js      # TailwindCSS configuration
├── postcss.config.js       # PostCSS configuration
└── README.md               # This file
```

### Machine Learning Approach

1. **Data Preprocessing**
   - Handle missing values and duplicates
   - Text normalization and cleaning
   - Feature combination (genre + director + cast + description)

2. **Feature Extraction**
   - TF-IDF Vectorization with n-grams (1,2)
   - Stop word removal
   - Maximum 5000 features for performance

3. **Similarity Computation**
   - Cosine similarity matrix calculation
   - Efficient similarity search and ranking

4. **Recommendation Generation**
   - Content-based filtering
   - Configurable number of recommendations
   - Similarity score display

## Configuration

Environment variables can be set in `.env` file:

```env
FLASK_SECRET_KEY=your-secret-key-here
FLASK_DEBUG=True
UPLOAD_FOLDER=uploads
MAX_CONTENT_LENGTH=16777216
OPENAI_API_KEY=your-openai-api-key-here
```

### OpenAI Integration

The application now includes AI-powered movie commentary using OpenAI's GPT-3.5-turbo model. To enable this feature:

1. **Get an OpenAI API Key**: Sign up at [OpenAI](https://platform.openai.com/) and generate an API key
2. **Set Environment Variable**: Add your API key to the `.env` file:
   ```env
   OPENAI_API_KEY=sk-your-actual-api-key-here
   ```
3. **Restart Application**: The AI commentary will be automatically enabled when the API key is configured

The AI commentary provides personalized movie recommendations based on user preferences and movie characteristics. If the OpenAI API is unavailable, the system will fall back to generic recommendations.

## Development

### CSS Development
```bash
npm run build-css  # Watch for changes and rebuild CSS
```

### Adding Features
- Routes: Add new blueprints in `app/backend/routes/`
- ML Models: Extend utilities in `app/backend/utils/`
- Frontend: Modify templates and JavaScript in respective folders

## Troubleshooting

### Common Issues

1. **"Module not found" errors**
   - Ensure virtual environment is activated
   - Run `pip install -r requirements.txt`

2. **CSS not loading**
   - Run `npm install` and `npm run build-css`
   - Check TailwindCSS compilation

3. **File upload errors**
   - Verify CSV format and file size (<16MB)
   - Check upload folder permissions

4. **No recommendations found**
   - Ensure movie title exists in dataset
   - Check for typos (autocomplete helps)
   - Try partial movie names

## Future Enhancements

- 🗄️ Database integration for persistent storage
- 👤 User authentication and personalized recommendations
- 🔄 Collaborative filtering algorithms
- 📱 Mobile app development
- 🎯 Advanced ML models (neural networks, deep learning)
- 📈 Recommendation analytics and feedback

## License

This project is open source and available under the MIT License.

## Contributing

Contributions are welcome! Please feel free to submit issues, feature requests, or pull requests.

---

**Movie DJ** - Discover your next favorite movie with AI! 🍿✨
# Movie DJ - AI-Powered Movie Recommendation System

## Overview

This implementation adds a comprehensive AI-powered movie recommendation system to the Movie DJ Flask application. The system includes collaborative filtering using the Surprise library, AI-generated recommendations with OpenAI, and a user-friendly interface with DJ-style narration.

## Features Implemented

### 1. Watched Movies Tracking
- **AJAX Integration**: Users can mark movies as watched using AJAX requests
- **Database Storage**: Watched movies are stored in the `user_watched_movies` table
- **Real-time Updates**: Frontend updates immediately when movies are marked as watched
- **Watched Count Badge**: Navigation shows the number of watched movies

### 2. Machine Learning Recommendations
- **scikit-learn Integration**: Uses cosine similarity and NMF (Non-negative Matrix Factorization)
- **Training Script**: `train_model_alternative.py` for training recommendation models (Windows-compatible)
- **Database Integration**: Recommendations stored in the `recommendations` table
- **Collaborative Filtering**: User-based and matrix factorization approaches

### 3. AI-Powered Recommendations
- **OpenAI Integration**: Uses GPT-3.5-turbo for personalized recommendations
- **DJ-Style Narration**: AI generates charismatic, music-themed commentary
- **Fallback System**: Graceful degradation when AI is unavailable
- **Personalized Prompts**: Recommendations based on user's watching history

### 4. User Interface
- **Recommendations Page**: `/recommendations` route with AI narration
- **Movie Cards**: Interactive cards with "Mark as Watched" and "Add to Watchlist" buttons
- **Responsive Design**: Works on desktop and mobile devices
- **Real-time Feedback**: Notifications and visual feedback for user actions

## Database Schema

### Tables
1. **users**: User accounts and authentication
2. **movies**: Movie metadata from TMDB
3. **user_watched_movies**: User's watched movies with ratings
4. **recommendations**: ML-generated recommendations with AI commentary

### Key Relationships
- Users can watch multiple movies
- Movies can be watched by multiple users
- Recommendations are personalized per user
- AI commentary is stored with each recommendation

## API Endpoints

### Watched Movies
- `POST /mark_watched`: Mark a movie as watched
- `DELETE /unmark_watched`: Remove movie from watched list
- `GET /api/watched-movies`: Get user's watched movies (paginated)
- `GET /api/watched-status/<movie_id>`: Check if movie is watched

### Recommendations
- `GET /recommendations`: Display personalized recommendations page
- `POST /ai-recommendations/generate-from-watched`: Generate AI recommendations
- `POST /ai-recommendations/feedback`: Record user feedback on recommendations

### Health Checks
- `GET /api/health/database`: Database health check
- `GET /status`: Application status

## Installation and Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Environment Variables
Create a `.env` file with:
```env
FLASK_SECRET_KEY=your-secret-key
OPENAI_API_KEY=your-openai-api-key
TMDB_API_KEY=your-tmdb-api-key
DATABASE_URL=sqlite:///movie_dj.db
FLASK_DEBUG=True
```

### 3. Database Setup
```bash
# Initialize database
python setup_database.py

# Run migrations (if using Flask-Migrate)
flask db upgrade
```

### 4. Start the Application
```bash
python run.py
```

## Usage

### 1. User Flow
1. **Login**: Use demo/demo123 or create a new account
2. **Browse Movies**: Search or browse by genre
3. **Mark as Watched**: Click "Mark as Watched" on movie cards
4. **Get Recommendations**: Visit `/recommendations` for personalized picks
5. **Train Model**: Run `python train_model.py` to generate ML recommendations

### 2. Training the Model
```bash
# Basic training (Windows-compatible)
python train_model_alternative.py

# Custom parameters
python train_model_alternative.py --algorithm cosine --top-n 15
python train_model_alternative.py --algorithm nmf --top-n 15 --n-components 100
```

### 3. Testing the System
```bash
# Run comprehensive tests
python test_recommendation_system.py
```

## Technical Implementation

### 1. Machine Learning Pipeline
```python
# Load data from database
df = trainer.load_watched_data()

# Create user-movie matrix
trainer.prepare_user_movie_matrix(df)

# Train model (cosine similarity or NMF)
trainer.train_model('cosine')  # or 'nmf' for matrix factorization

# Generate recommendations
recommendations = trainer.generate_recommendations(top_n=10)

# Save to database
trainer.save_recommendations(recommendations)
```

### 2. AI Recommendation Service
```python
# Generate AI recommendations
result = ai_recommendation_service.generate_recommendations_from_watched(
    user_id=1, 
    count=10
)

# Get DJ-style narration
narration = generate_dj_narration(recommendations, watched_count)
```

### 3. Frontend Integration
```javascript
// Mark movie as watched
const response = await fetch('/mark_watched', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ movie_id: movieId })
});

// Update watched count badge
document.dispatchEvent(new CustomEvent('movieWatched'));
```

## Error Handling

### 1. API Failures
- Graceful fallback to popular movies when AI is unavailable
- User-friendly error messages
- Retry mechanisms for transient failures

### 2. Database Errors
- Transaction rollback on failures
- Duplicate entry handling
- Connection error recovery

### 3. Frontend Errors
- Loading states for all async operations
- Toast notifications for user feedback
- Graceful degradation for network issues

## Performance Considerations

### 1. Database Optimization
- Indexed foreign keys for fast joins
- Pagination for large result sets
- Efficient queries with proper joins

### 2. Caching
- TMDB API response caching
- Recommendation caching for frequently accessed data
- Static asset optimization

### 3. Model Training
- Incremental training for new data
- Background job processing for large datasets
- Model versioning and A/B testing

## Security Features

### 1. Authentication
- Flask-Login integration
- Session management
- CSRF protection

### 2. API Security
- Input validation and sanitization
- Rate limiting for API endpoints
- Secure environment variable handling

### 3. Data Privacy
- User data isolation
- Secure password hashing
- GDPR-compliant data handling

## Monitoring and Logging

### 1. Application Logs
- Structured logging with different levels
- Error tracking and alerting
- Performance metrics

### 2. Model Performance
- Cross-validation results
- Recommendation accuracy metrics
- User engagement tracking

### 3. System Health
- Database connection monitoring
- API endpoint health checks
- Resource usage tracking

## Future Enhancements

### 1. Advanced ML Features
- Deep learning models (Neural Collaborative Filtering)
- Content-based filtering
- Hybrid recommendation systems

### 2. User Experience
- Personalized movie trailers
- Social features (friend recommendations)
- Watchlist management

### 3. Analytics
- User behavior analytics
- Recommendation effectiveness tracking
- A/B testing framework

## Troubleshooting

### Common Issues

1. **Model Training Fails**
   - Check if scikit-learn is installed
   - Verify database has watched movies data
   - Check TMDB API key configuration
   - Use `train_model_alternative.py` for Windows compatibility

2. **AI Recommendations Not Working**
   - Verify OpenAI API key is set
   - Check API quota and billing
   - Review error logs for specific issues

3. **Frontend Not Updating**
   - Check browser console for JavaScript errors
   - Verify CSRF tokens are properly configured
   - Check network connectivity

### Debug Commands
```bash
# Check database health
python check_db_direct.py

# Test AI recommendations
python test_ai_recommendations.py

# Verify watched movies
python check_watched_movies.py
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Implement your changes
4. Add tests for new functionality
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions:
- Check the documentation
- Review existing issues
- Create a new issue with detailed information
- Contact the development team

---

**Movie DJ** - Where AI meets your cinematic taste! 🎬🎵 
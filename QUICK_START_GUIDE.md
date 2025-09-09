# 🎬 Movie DJ - Quick Start Guide

## 🚀 Get Started in 5 Minutes

### 1. **Install Dependencies**
```bash
pip install -r requirements.txt
```

### 2. **Set Up Environment Variables**
Create a `.env` file in the project root:
```env
FLASK_SECRET_KEY=your-secret-key-here
OPENAI_API_KEY=your-openai-api-key
TMDB_API_KEY=your-tmdb-api-key
DATABASE_URL=sqlite:///movie_dj.db
FLASK_DEBUG=True
```

### 3. **Start the Application**
```bash
python run.py
```

### 4. **Access the Application**
- Open your browser to: `http://127.0.0.1:5000`
- Login with: `demo` / `demo123`

### 5. **Start Using the System**
1. **Browse Movies**: Search or explore by genre
2. **Mark as Watched**: Click the button on movie cards
3. **Get Recommendations**: Visit `/recommendations` for AI picks
4. **Train ML Model**: Run `python train_model_alternative.py`

## 🎯 Key Features to Try

### **Watched Movies Tracking**
- Click "Mark as Watched" on any movie card
- Watch the real-time count update in the navigation
- View your watched movies at `/watched-movies`

### **AI Recommendations**
- Visit `/recommendations` for personalized picks
- Enjoy DJ-style AI narration about your recommendations
- See AI commentary for each recommended movie

### **Machine Learning Training**
```bash
# Quick training with cosine similarity
python train_model_alternative.py

# Advanced training with NMF
python train_model_alternative.py --algorithm nmf --top-n 15
```

## 🔧 Troubleshooting

### **Common Issues**

1. **"Cannot connect to server"**
   - Make sure you ran `python run.py`
   - Check if port 5000 is available

2. **"No recommendations found"**
   - Mark some movies as watched first
   - Wait for the system to generate recommendations

3. **"TMDB API errors"**
   - Verify your TMDB API key in `.env`
   - Check your internet connection

4. **"OpenAI API errors"**
   - Verify your OpenAI API key in `.env`
   - Check your OpenAI account billing

### **Testing the System**
```bash
# Run comprehensive tests
python test_recommendation_system.py

# Check database health
python check_db_direct.py
```

## 📱 User Flow Example

1. **Login** → `demo` / `demo123`
2. **Search Movies** → Search for "Inception"
3. **Mark as Watched** → Click the button on Inception
4. **Browse Genres** → Click on "Action" genre
5. **Mark More Movies** → Mark 3-4 action movies as watched
6. **Get Recommendations** → Visit `/recommendations`
7. **Enjoy AI Commentary** → Read the DJ-style narration
8. **Train Model** → Run the training script
9. **See ML Recommendations** → Refresh the recommendations page

## 🎵 What You'll Experience

### **AI DJ Narration**
> "🎵 Hey there, movie explorer! 🎵
> 
> Your Movie DJ here, and I'm loving the vibe you're bringing with your 5 movie adventures! I've been analyzing your taste and I've got some fresh tracks that I think will really hit the spot.
> 
> These recommendations are like discovering new artists that match your favorite genres - they've got that same energy and style that you've been vibing with! 🎬🎶"

### **Real-time Updates**
- Watched count badge updates instantly
- Movie cards show watched status
- Notifications for all actions

### **Personalized Experience**
- Recommendations based on your actual watching history
- AI commentary tailored to your preferences
- Machine learning improves with more data

## 🎉 Success Indicators

✅ **System Working When:**
- You can mark movies as watched
- Watched count badge shows numbers
- `/recommendations` page loads with AI narration
- Training script runs without errors
- No console errors in browser

## 📞 Need Help?

1. **Check the logs**: Look for error messages in the terminal
2. **Run tests**: `python test_recommendation_system.py`
3. **Check database**: `python check_db_direct.py`
4. **Review documentation**: `RECOMMENDATION_SYSTEM_README.md`

---

**🎬 Movie DJ** - Your personal AI-powered movie recommendation system! 🎵 
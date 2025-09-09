#!/usr/bin/env python3
"""
Debug script to identify the cause of 500 error in AI recommendations
"""

import os
import sys
from pathlib import Path

# Add the app directory to the Python path
app_dir = Path(__file__).parent / 'app'
sys.path.insert(0, str(app_dir))

from backend import create_app
from app.backend.database import db, UserWatchedMovie, Movie, Recommendation
from backend.models.user import User
from backend.services.ai_recommendation_service import ai_recommendation_service

def debug_ai_issue():
    """Debug the AI recommendations 500 error"""
    try:
        app = create_app()
        
        with app.app_context():
            print("🔍 Debugging AI Recommendations 500 Error...")
            
            # Check if demo user exists
            user = User.query.filter_by(username='demo').first()
            if not user:
                print("❌ Demo user not found")
                return
            
            print(f"✅ Found user: {user.username} (ID: {user.id})")
            
            # Check watched movies
            watched_movies = UserWatchedMovie.query.filter_by(user_id=user.id).all()
            print(f"📊 User has {len(watched_movies)} watched movies")
            
            if not watched_movies:
                print("⚠️  No watched movies found")
                print("   This would cause the AI service to return early with a message")
                return
            
            # Check each watched movie
            print("\n📺 Watched Movies Details:")
            for i, watched in enumerate(watched_movies):
                movie = Movie.query.get(watched.movie_id)
                print(f"  {i+1}. Movie ID: {watched.movie_id}, TMDB ID: {watched.tmdb_id}")
                if movie:
                    print(f"     Title: {movie.title}")
                else:
                    print(f"     ❌ Movie not found in database!")
            
            # Test the AI service step by step
            print("\n🤖 Testing AI Service Step by Step...")
            
            try:
                # Step 1: Initialize OpenAI client
                print("   Step 1: Initializing OpenAI client...")
                ai_recommendation_service._initialize_client()
                if ai_recommendation_service.client:
                    print("   ✅ OpenAI client initialized")
                else:
                    print("   ⚠️  OpenAI client not available, will use fallback")
                
                # Step 2: Get watched movies
                print("   Step 2: Getting watched movies...")
                watched_movies = UserWatchedMovie.query.filter_by(user_id=user.id).all()
                print(f"   ✅ Found {len(watched_movies)} watched movies")
                
                # Step 3: Get TMDB service
                print("   Step 3: Getting TMDB service...")
                tmdb_service = ai_recommendation_service._get_tmdb_service()
                print("   ✅ TMDB service obtained")
                
                # Step 4: Get movie details from TMDB
                print("   Step 4: Getting movie details from TMDB...")
                watched_movie_details = []
                for watched in watched_movies[:3]:  # Test with first 3 movies
                    try:
                        movie_details = tmdb_service.get_movie_details(watched.tmdb_id)
                        if movie_details:
                            movie_details['watched_at'] = watched.watched_at
                            movie_details['rating'] = watched.rating
                            watched_movie_details.append(movie_details)
                            print(f"   ✅ Got details for TMDB ID {watched.tmdb_id}")
                        else:
                            print(f"   ⚠️  No details for TMDB ID {watched.tmdb_id}")
                    except Exception as e:
                        print(f"   ❌ Error getting details for TMDB ID {watched.tmdb_id}: {e}")
                
                print(f"   ✅ Got details for {len(watched_movie_details)} movies")
                
                if not watched_movie_details:
                    print("   ❌ No movie details available - this would cause the service to return early")
                    return
                
                # Step 5: Generate recommendations
                print("   Step 5: Generating recommendations...")
                if ai_recommendation_service.client:
                    print("   Using AI recommendations...")
                    recommendations = ai_recommendation_service._generate_ai_recommendations(watched_movie_details, 3)
                else:
                    print("   Using fallback recommendations...")
                    recommendations = ai_recommendation_service._generate_fallback_recommendations(watched_movie_details, 3)
                
                print(f"   ✅ Generated {len(recommendations)} recommendations")
                
                # Step 6: Save recommendations to database
                print("   Step 6: Saving recommendations to database...")
                saved_recommendations = []
                for rec in recommendations:
                    try:
                        # Find the local movie that corresponds to this TMDB ID
                        local_movie = Movie.query.filter_by(tmdb_id=rec['tmdb_id']).first()
                        
                        if not local_movie:
                            print(f"   Creating new movie for TMDB ID {rec['tmdb_id']}")
                            # If movie doesn't exist locally, create it
                            local_movie = Movie(
                                tmdb_id=rec['tmdb_id'],
                                title=rec.get('title', 'Unknown'),
                                year=rec.get('year'),
                                director=rec.get('director'),
                                poster_url=rec.get('poster_url'),
                                backdrop_url=rec.get('backdrop_url'),
                                rating=rec.get('rating'),
                                vote_count=rec.get('vote_count'),
                                plot=rec.get('plot'),
                                runtime=rec.get('runtime')
                            )
                            
                            # Set genre IDs if available
                            if rec.get('genre_ids'):
                                local_movie.set_genre_ids(rec['genre_ids'])
                            
                            # Set cast if available
                            if rec.get('cast'):
                                local_movie.set_cast(rec['cast'])
                            
                            db.session.add(local_movie)
                            db.session.flush()  # Get the ID without committing
                            print(f"   ✅ Created movie with local ID {local_movie.id}")
                        else:
                            print(f"   ✅ Found existing movie with local ID {local_movie.id}")
                        
                        # Save recommendation with the local movie ID
                        recommendation = Recommendation(
                            user_id=user.id,
                            movie_id=local_movie.id,
                            ai_commentary=rec['commentary'],
                            action='none'
                        )
                        db.session.add(recommendation)
                        
                        saved_recommendations.append({
                            'id': recommendation.id,
                            'movie': rec,
                            'commentary': rec['commentary'],
                            'confidence_score': rec.get('confidence_score', 0.8)
                        })
                        
                        print(f"   ✅ Saved recommendation {recommendation.id}")
                        
                    except Exception as e:
                        print(f"   ❌ Error saving recommendation: {e}")
                        import traceback
                        traceback.print_exc()
                
                # Commit all changes
                print("   Step 7: Committing to database...")
                db.session.commit()
                print(f"   ✅ Successfully saved {len(saved_recommendations)} recommendations")
                
                print("\n🎉 AI Service Debug Complete!")
                print("✅ No 500 error found in the AI service")
                print("   The issue might be elsewhere in the web interface")
                
            except Exception as e:
                print(f"❌ Error during AI service test: {e}")
                import traceback
                traceback.print_exc()
            
    except Exception as e:
        print(f"❌ Error in debug: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_ai_issue() 
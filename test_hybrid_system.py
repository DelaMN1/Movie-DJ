#!/usr/bin/env python3
"""
Test script for the Hybrid TMDB + OMDB Recommendation System
"""

import sys
import os
from pathlib import Path

# Add the app directory to the Python path
app_dir = Path(__file__).parent / 'app'
sys.path.insert(0, str(app_dir))

def test_hybrid_system():
    try:
        from backend import create_app
        from backend.services.tmdb_recommendation_service import tmdb_recommendation_service
        
        print("🧪 Testing Hybrid TMDB + OMDB Recommendation System...")
        print("=" * 60)
        
        # Create Flask app and context
        app = create_app()
        with app.app_context():
            # Test service initialization
            print("🔧 Testing service initialization...")
            if tmdb_recommendation_service.tmdb_service:
                print("✅ TMDB service initialized successfully")
            else:
                print("❌ TMDB service failed to initialize")
                return
            
            # Test OMDB API key
            print("\n🔑 Testing OMDB API key...")
            if tmdb_recommendation_service.omdb_api_key:
                print(f"✅ OMDB API key found: {tmdb_recommendation_service.omdb_api_key[:8]}...")
                print("🎉 Hybrid mode enabled!")
            else:
                print("⚠️  No OMDB API key found - using TMDB only")
            
            # Test recommendation generation
            print("\n📊 Testing hybrid recommendation generation...")
            try:
                recommendations = tmdb_recommendation_service.generate_recommendations(
                    user_id=1, 
                    count=20
                )
                
                if recommendations:
                    print(f"✅ Generated {len(recommendations)} hybrid recommendations")
                    
                    # Analyze sources
                    sources = {}
                    for rec in recommendations:
                        source = rec.get('source', 'Unknown')
                        sources[source] = sources.get(source, 0) + 1
                    
                    print("\n📈 Recommendation Sources:")
                    for source, count in sources.items():
                        print(f"   {source}: {count} movies")
                    
                    # Show sample recommendations
                    print("\n🎬 Sample Hybrid Recommendations:")
                    for i, rec in enumerate(recommendations[:5], 1):
                        print(f"  {i}. {rec.get('title', 'Unknown')} ({rec.get('year', 'N/A')})")
                        print(f"     Source: {rec.get('source', 'Unknown')}")
                        print(f"     Genre: {rec.get('genre', 'N/A')}")
                        print()
                        
                else:
                    print("❌ No recommendations generated")
                    
            except Exception as e:
                print(f"❌ Error generating recommendations: {e}")
                
            # Test clear recommendations
            print("\n🗑️  Testing clear recommendations...")
            try:
                deleted_count = tmdb_recommendation_service.clear_user_recommendations(1)
                print(f"✅ Cleared {deleted_count} previous recommendations")
            except Exception as e:
                print(f"❌ Error clearing recommendations: {e}")
                
        print("\n" + "=" * 60)
        print("🎉 Hybrid System Test Complete!")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_hybrid_system() 
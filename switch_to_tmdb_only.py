#!/usr/bin/env python3
"""
Switch to TMDB-Only Recommendations

This script helps you switch from AI-based recommendations to TMDB-only recommendations
to avoid API costs and quotas.
"""

import os
import shutil
from pathlib import Path

def switch_to_tmdb_only():
    """Switch the application to use TMDB-only recommendations"""
    
    print("🎬 Switching to TMDB-Only Recommendations")
    print("=" * 50)
    
    # Step 1: Backup current .env file
    env_file = Path('.env')
    if env_file.exists():
        backup_file = Path('.env.backup')
        shutil.copy2(env_file, backup_file)
        print("✅ Backed up current .env file to .env.backup")
    else:
        print("⚠️  No .env file found, creating new one")
    
    # Step 2: Comment out AI API keys in .env
    env_content = ""
    if env_file.exists():
        with open(env_file, 'r') as f:
            env_content = f.read()
    
    # Comment out AI API keys
    lines = env_content.split('\n')
    new_lines = []
    
    for line in lines:
        if line.strip().startswith('OPENAI_API_KEY='):
            new_lines.append(f"# {line}  # Disabled - using TMDB-only recommendations")
        elif line.strip().startswith('GEMINI_API_KEY='):
            new_lines.append(f"# {line}  # Disabled - using TMDB-only recommendations")
        else:
            new_lines.append(line)
    
    # Add TMDB-only configuration
    if not any('TMDB_API_KEY=' in line for line in new_lines):
        new_lines.append("\n# TMDB-Only Configuration")
        new_lines.append("# TMDB_API_KEY=d30d5ced29a8a04c86bbb6f053dd8129  # Default key (free)")
        new_lines.append("# You can get your own free key at: https://www.themoviedb.org/settings/api")
    
    # Write updated .env file
    with open(env_file, 'w') as f:
        f.write('\n'.join(new_lines))
    
    print("✅ Commented out AI API keys in .env file")
    
    # Step 3: Create TMDB-only navigation link
    print("\n📋 Next Steps:")
    print("1. Restart your Flask application")
    print("2. Visit: /tmdb-recommendations/recommendations-page")
    print("3. Click 'Generate Recommendations' to test")
    
    # Step 4: Show available endpoints
    print("\n🌐 Available TMDB-Only Endpoints:")
    print("• /tmdb-recommendations/recommendations-page - Main interface")
    print("• /tmdb-recommendations/generate - Generate recommendations")
    print("• /tmdb-recommendations/user-stats - View your statistics")
    print("• /tmdb-recommendations/health - System health check")
    
    # Step 5: Benefits summary
    print("\n✨ Benefits of TMDB-Only System:")
    print("✅ No API costs")
    print("✅ No usage quotas")
    print("✅ Instant recommendations (<1 second)")
    print("✅ Always available")
    print("✅ Personalized based on your watch history")
    print("✅ DJ-style commentary")
    print("✅ Like/dislike feedback system")
    
    # Step 6: Test command
    print("\n🧪 Test the system:")
    print("python test_tmdb_recommendations.py")
    
    print("\n" + "=" * 50)
    print("🎉 Successfully switched to TMDB-only recommendations!")
    print("Your Movie DJ is now running completely free! 🎬🎵")

def restore_ai_services():
    """Restore AI services (if needed later)"""
    
    print("🤖 Restoring AI Services")
    print("=" * 30)
    
    backup_file = Path('.env.backup')
    if backup_file.exists():
        shutil.copy2(backup_file, Path('.env'))
        print("✅ Restored .env file from backup")
        print("⚠️  You'll need to add your AI API keys back to use AI services")
    else:
        print("❌ No backup file found")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "restore":
        restore_ai_services()
    else:
        switch_to_tmdb_only() 
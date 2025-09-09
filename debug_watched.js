// Simple debug script for watched movies feature
console.log('🔍 Debug script loaded');

// Test if we can find the buttons
document.addEventListener('DOMContentLoaded', function() {
    console.log('🔍 DOM Content Loaded');
    
    // Check if we're on a genre page
    const moviesGrid = document.getElementById('moviesGrid');
    if (moviesGrid) {
        console.log('✅ Found movies grid');
    } else {
        console.log('❌ No movies grid found');
    }
    
    // Look for mark-watched buttons
    const watchedButtons = document.querySelectorAll('.mark-watched-btn');
    console.log(`🔍 Found ${watchedButtons.length} mark-watched buttons`);
    
    if (watchedButtons.length > 0) {
        console.log('✅ Buttons found!');
        watchedButtons.forEach((button, index) => {
            console.log(`Button ${index}:`, {
                movieId: button.dataset.movieId,
                classes: button.className,
                text: button.textContent.trim()
            });
            
            // Add a simple click handler for testing
            button.addEventListener('click', function(e) {
                e.preventDefault();
                console.log('🎯 Button clicked!');
                console.log('Movie ID:', this.dataset.movieId);
                
                // Test the API call
                testMarkWatched(this.dataset.movieId);
            });
        });
    } else {
        console.log('❌ No mark-watched buttons found');
        
        // Let's see what buttons are actually on the page
        const allButtons = document.querySelectorAll('button');
        console.log(`🔍 Found ${allButtons.length} total buttons on page`);
        allButtons.forEach((btn, index) => {
            console.log(`Button ${index}:`, {
                classes: btn.className,
                text: btn.textContent.trim().substring(0, 50)
            });
        });
    }
});

async function testMarkWatched(movieId) {
    console.log('🧪 Testing mark_watched API...');
    
    try {
        const response = await fetch('/mark_watched', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                movie_id: parseInt(movieId)
            })
        });
        
        console.log('📡 Response status:', response.status);
        const data = await response.json();
        console.log('📡 Response data:', data);
        
        if (data.status === 'success') {
            console.log('✅ API call successful!');
            // Try to update the button
            updateButton(movieId);
        } else {
            console.log('❌ API call failed:', data.message);
        }
        
    } catch (error) {
        console.error('❌ Network error:', error);
    }
}

function updateButton(movieId) {
    console.log('🎨 Updating button for movie:', movieId);
    
    const button = document.querySelector(`[data-movie-id="${movieId}"]`);
    if (button) {
        console.log('✅ Found button to update');
        
        // Change the button appearance
        button.style.backgroundColor = '#dcfce7'; // green-100
        button.style.color = '#15803d'; // green-700
        button.style.borderColor = '#86efac'; // green-300
        button.disabled = true;
        
        // Update the text
        const btnText = button.querySelector('.btn-text');
        if (btnText) {
            btnText.textContent = 'Watched ✅';
        }
        
        // Update the icon
        const btnIcon = button.querySelector('.btn-icon i');
        if (btnIcon) {
            btnIcon.className = 'fas fa-check';
        }
        
        console.log('✅ Button updated successfully!');
    } else {
        console.log('❌ Could not find button to update');
    }
}

// Add a global function to test from console
window.testWatchedFeature = function() {
    console.log('🧪 Manual test triggered');
    const buttons = document.querySelectorAll('.mark-watched-btn');
    if (buttons.length > 0) {
        console.log('Clicking first button...');
        buttons[0].click();
    } else {
        console.log('No buttons found to test');
    }
}; 
/**
 * Watched Movies JavaScript
 * Handles marking and unmarking movies as watched
 */

document.addEventListener('DOMContentLoaded', function() {
    console.log('🎬 Watched Movies JavaScript loaded');
    
    // Attach click handlers to mark-watched buttons
    attachWatchedButtonHandlers();
    
    // Initialize watched status for existing buttons
    initializeWatchedStatus();
});

/**
 * Attach click handlers to all mark-watched buttons
 */
function attachWatchedButtonHandlers() {
    const watchedButtons = document.querySelectorAll('.mark-watched-btn');
    
    watchedButtons.forEach(button => {
        button.addEventListener('click', handleWatchedButtonClick);
    });
    
    console.log(`Attached handlers to ${watchedButtons.length} watched buttons`);
}

/**
 * Handle click on watched button
 */
async function handleWatchedButtonClick(event) {
    event.preventDefault();
    
    const button = event.currentTarget;
    const movieId = button.dataset.movieId;
    
    if (!movieId) {
        console.error('No movie ID found on button');
        return;
    }
    
    // Show loading state
    showButtonLoading(button);
    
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
        
        const data = await response.json();
        
        if (data.status === 'success') {
            // Update button to show watched state
            updateButtonToWatched(button);
            showNotification('Movie marked as watched!', 'success');
            
            // Dispatch custom event to update watched count badge
            document.dispatchEvent(new CustomEvent('movieWatched'));
        } else {
            // Show error message
            showNotification(data.message || 'Failed to mark movie as watched', 'error');
            hideButtonLoading(button);
        }
        
    } catch (error) {
        console.error('Error marking movie as watched:', error);
        showNotification('Network error. Please try again.', 'error');
        hideButtonLoading(button);
    }
}

/**
 * Initialize watched status for buttons based on server data
 */
function initializeWatchedStatus() {
    const watchedButtons = document.querySelectorAll('.watched-btn');
    
    watchedButtons.forEach(button => {
        const movieId = button.dataset.movieId;
        const isWatched = button.classList.contains('watched');
        
        if (isWatched) {
            updateButtonToWatched(button);
        }
    });
}

/**
 * Update button to show watched state
 */
function updateButtonToWatched(button) {
    // Remove loading state
    hideButtonLoading(button);
    
    // Update button appearance
    button.classList.remove('unwatched', 'bg-gray-100', 'hover:bg-gray-200', 'text-gray-700', 'border-gray-300');
    button.classList.add('watched', 'bg-green-100', 'text-green-700', 'border-green-300', 'cursor-not-allowed');
    button.disabled = true;
    
    // Update button content
    const btnText = button.querySelector('.btn-text');
    const btnIcon = button.querySelector('.btn-icon i');
    
    if (btnText) {
        btnText.textContent = 'Watched ✅';
    }
    
    if (btnIcon) {
        btnIcon.className = 'fas fa-check';
    }
}

/**
 * Show loading state on button
 */
function showButtonLoading(button) {
    const spinner = button.querySelector('.loading-spinner');
    const btnText = button.querySelector('.btn-text');
    const btnIcon = button.querySelector('.btn-icon');
    
    if (spinner) {
        spinner.classList.remove('hidden');
    }
    
    if (btnText) {
        btnText.textContent = 'Marking...';
    }
    
    if (btnIcon) {
        btnIcon.style.display = 'none';
    }
    
    button.disabled = true;
}

/**
 * Hide loading state on button
 */
function hideButtonLoading(button) {
    const spinner = button.querySelector('.loading-spinner');
    const btnIcon = button.querySelector('.btn-icon');
    
    if (spinner) {
        spinner.classList.add('hidden');
    }
    
    if (btnIcon) {
        btnIcon.style.display = 'flex';
    }
    
    button.disabled = false;
}

/**
 * Show notification message
 */
function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `fixed top-4 right-4 z-50 px-6 py-3 rounded-lg shadow-lg transition-all duration-300 transform translate-x-full ${
        type === 'success' ? 'bg-green-500 text-white' :
        type === 'error' ? 'bg-red-500 text-white' :
        'bg-blue-500 text-white'
    }`;
    notification.textContent = message;
    
    // Add to page
    document.body.appendChild(notification);
    
    // Animate in
    setTimeout(() => {
        notification.classList.remove('translate-x-full');
    }, 100);
    
    // Remove after 3 seconds
    setTimeout(() => {
        notification.classList.add('translate-x-full');
        setTimeout(() => {
            if (notification.parentNode) {
                notification.parentNode.removeChild(notification);
            }
        }, 300);
    }, 3000);
}

/**
 * Check if a movie is watched by the current user
 */
async function checkWatchedStatus(movieId) {
    try {
        const response = await fetch(`/api/watched-status/${movieId}`);
        const data = await response.json();
        
        return data.watched || false;
    } catch (error) {
        console.error('Error checking watched status:', error);
        return false;
    }
}

/**
 * Refresh watched status for all buttons
 */
async function refreshWatchedStatus() {
    const watchedButtons = document.querySelectorAll('.watched-btn');
    
    for (const button of watchedButtons) {
        const movieId = button.dataset.movieId;
        const isWatched = await checkWatchedStatus(movieId);
        
        if (isWatched) {
            updateButtonToWatched(button);
        }
    }
} 
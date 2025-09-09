/**
 * Movie DJ Frontend JavaScript
 * Handles file upload, AJAX requests, and UI interactions
 */

// Global variables
let datasetLoaded = true; // Always true now with sample data
let currentMovies = [];

// DOM elements
const statusCard = document.getElementById('status-card');
const datasetInfo = document.getElementById('dataset-info');
const recommendationSection = document.getElementById('recommendation-section');
const recommendationForm = document.getElementById('recommendation-form');
const movieInput = document.getElementById('movie-input');
const resultsSection = document.getElementById('results-section');
const resultsContainer = document.getElementById('results-container');
const loadingOverlay = document.getElementById('loading-overlay');

// Initialize app
document.addEventListener('DOMContentLoaded', function() {
    checkAppStatus();
    setupEventListeners();
});

// Event listeners
function setupEventListeners() {
    // Recommendation form submission
    recommendationForm.addEventListener('submit', handleRecommendationRequest);
    
    // Movie input autocomplete (basic implementation)
    movieInput.addEventListener('input', debounce(handleMovieInputChange, 300));
}

// Check application status on load
async function checkAppStatus() {
    try {
        const response = await fetch('/status');
        const data = await response.json();
        
        if (data.success) {
            updateStatusCard(data.status);
            if (data.status.dataset_loaded && data.status.model_trained) {
                datasetLoaded = true;
                loadMovieList();
            }
        }
    } catch (error) {
        console.error('Error checking status:', error);
    }
}

// Removed file upload functionality - using sample data

// Handle recommendation request
async function handleRecommendationRequest(e) {
    e.preventDefault();
    
    if (!datasetLoaded) {
        showFlashMessage('Please upload a dataset first', 'error');
        return;
    }
    
    const movieTitle = movieInput.value.trim();
    const numRecommendations = document.getElementById('num-recommendations').value;
    
    // Show loading state
    showLoading(true);
    
    try {
        const response = await fetch('/recommend', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                movie_title: movieTitle,
                num_recommendations: parseInt(numRecommendations)
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            displayRecommendations(data.result);
            resultsSection.style.display = 'block';
            resultsSection.scrollIntoView({ behavior: 'smooth' });
        } else {
            showFlashMessage(data.message, 'error');
            if (data.suggestions && data.suggestions.length > 0) {
                showMovieSuggestions(data.suggestions);
            }
        }
    } catch (error) {
        showFlashMessage('Failed to get recommendations. Please try again.', 'error');
        console.error('Recommendation error:', error);
    } finally {
        showLoading(false);
    }
}

// Display recommendations
function displayRecommendations(result) {
    let html = '';
    
    // Show input movie if provided
    if (result.input_movie) {
        html += `
            <div class="mb-6 p-4 bg-green-50 border border-green-200 rounded-lg">
                <p class="text-green-800">
                    <i class="fas fa-check-circle mr-2"></i>
                    <strong>Based on:</strong> ${result.input_movie}
                </p>
            </div>
        `;
    } else if (result.type === 'random') {
        html += `
            <div class="mb-6 p-4 bg-blue-50 border border-blue-200 rounded-lg">
                <p class="text-blue-800">
                    <i class="fas fa-random mr-2"></i>
                    <strong>Random recommendations from your dataset</strong>
                </p>
            </div>
        `;
    }
    
    // Show recommendations grid
    if (result.recommendations && result.recommendations.length > 0) {
        html += '<div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">';
        
        result.recommendations.forEach((movie, index) => {
            html += `
                <div class="movie-card">
                    <div class="flex items-start justify-between mb-3">
                        <h4 class="text-lg font-semibold text-gray-900 flex-1">
                            ${movie.title}
                        </h4>
                        <span class="text-sm bg-accent text-white px-2 py-1 rounded ml-2">
                            #${index + 1}
                        </span>
                    </div>
                    
                    ${movie.similarity_score ? `
                        <div class="mb-2">
                            <span class="text-sm text-gray-600">Similarity: </span>
                            <span class="text-sm font-medium text-accent">
                                ${(movie.similarity_score * 100).toFixed(1)}%
                            </span>
                        </div>
                    ` : ''}
                    
                    <div class="space-y-1 text-sm text-gray-600">
                        ${movie.genre ? `<p><strong>Genre:</strong> ${movie.genre}</p>` : ''}
                        ${movie.director ? `<p><strong>Director:</strong> ${movie.director}</p>` : ''}
                        ${movie.year ? `<p><strong>Year:</strong> ${movie.year}</p>` : ''}
                        ${movie.rating ? `<p><strong>Rating:</strong> ${movie.rating}</p>` : ''}
                        ${movie.cast || movie.actors ? `<p><strong>Cast:</strong> ${movie.cast || movie.actors}</p>` : ''}
                    </div>
                </div>
            `;
        });
        
        html += '</div>';
    } else {
        html += `
            <div class="text-center py-8 text-gray-500">
                <i class="fas fa-search text-4xl mb-4"></i>
                <p>No recommendations found</p>
            </div>
        `;
    }
    
    resultsContainer.innerHTML = html;
}

// Update status card
function updateStatusCard(status) {
    let html = '';
    let cardClass = 'card mb-8';
    
    if (status.dataset_loaded && status.model_trained) {
        cardClass += ' bg-green-50 border-green-200';
        html = `
            <div class="flex items-center">
                <i class="fas fa-check-circle text-green-500 mr-3"></i>
                <div>
                    <p class="text-green-800 font-medium">Dataset loaded and model trained</p>
                    <p class="text-green-600 text-sm">${status.total_movies} movies available for recommendations</p>
                </div>
            </div>
        `;
    } else if (status.dataset_loaded) {
        cardClass += ' bg-yellow-50 border-yellow-200';
        html = `
            <div class="flex items-center">
                <i class="fas fa-cog fa-spin text-yellow-500 mr-3"></i>
                <div>
                    <p class="text-yellow-800 font-medium">Training model...</p>
                    <p class="text-yellow-600 text-sm">Please wait while we process your data</p>
                </div>
            </div>
        `;
    } else {
        cardClass += ' bg-blue-50 border-blue-200';
        html = `
            <div class="flex items-center">
                <i class="fas fa-info-circle text-blue-500 mr-3"></i>
                <div>
                    <p class="text-blue-800 font-medium">Ready to start</p>
                    <p class="text-blue-600 text-sm">Upload a CSV file to begin getting recommendations</p>
                </div>
            </div>
        `;
    }
    
    statusCard.className = cardClass;
    statusCard.innerHTML = html;
}

// Update dataset info
function updateDatasetInfo(info) {
    let html = `
        <div class="space-y-3">
            <div class="flex justify-between">
                <span class="text-gray-600">Total Movies:</span>
                <span class="font-medium">${info.total_movies}</span>
            </div>
            <div class="flex justify-between">
                <span class="text-gray-600">Columns:</span>
                <span class="font-medium">${info.columns.length}</span>
            </div>
            <div class="border-t pt-3">
                <p class="text-gray-600 text-sm mb-2">Available columns:</p>
                <div class="flex flex-wrap gap-1">
                    ${info.columns.map(col => `
                        <span class="bg-gray-100 text-gray-700 px-2 py-1 rounded text-xs">${col}</span>
                    `).join('')}
                </div>
            </div>
            <div class="border-t pt-3">
                <p class="text-gray-600 text-sm mb-2">Sample movies:</p>
                <ul class="text-sm text-gray-700 space-y-1">
                    ${info.sample_movies.map(movie => `<li>• ${movie}</li>`).join('')}
                </ul>
            </div>
        </div>
    `;
    
    datasetInfo.innerHTML = html;
}

// Recommendation section is always visible with sample data

// Load movie list for autocomplete
async function loadMovieList() {
    try {
        const response = await fetch('/movies');
        const data = await response.json();
        
        if (data.success) {
            currentMovies = data.movies;
        }
    } catch (error) {
        console.error('Error loading movie list:', error);
    }
}

// Handle movie input change for autocomplete
function handleMovieInputChange(e) {
    const value = e.target.value.toLowerCase().trim();
    
    if (value.length < 2) {
        hideSuggestions();
        return;
    }
    
    const suggestions = currentMovies
        .filter(movie => movie.toLowerCase().includes(value))
        .slice(0, 5);
    
    showAutocompleteSuggestions(suggestions);
}

// Show autocomplete suggestions
function showAutocompleteSuggestions(suggestions) {
    let existingSuggestions = document.getElementById('autocomplete-suggestions');
    if (existingSuggestions) {
        existingSuggestions.remove();
    }
    
    if (suggestions.length === 0) return;
    
    const suggestionDiv = document.createElement('div');
    suggestionDiv.id = 'autocomplete-suggestions';
    suggestionDiv.className = 'absolute z-10 w-full bg-white border border-gray-300 rounded-lg shadow-lg mt-1';
    
    suggestions.forEach(suggestion => {
        const item = document.createElement('div');
        item.className = 'px-4 py-2 hover:bg-gray-100 cursor-pointer';
        item.textContent = suggestion;
        item.addEventListener('click', () => {
            movieInput.value = suggestion;
            hideSuggestions();
        });
        suggestionDiv.appendChild(item);
    });
    
    movieInput.parentNode.style.position = 'relative';
    movieInput.parentNode.appendChild(suggestionDiv);
}

// Hide suggestions
function hideSuggestions() {
    const suggestions = document.getElementById('autocomplete-suggestions');
    if (suggestions) {
        suggestions.remove();
    }
}

// Show movie suggestions when movie not found
function showMovieSuggestions(suggestions) {
    if (suggestions.length === 0) return;
    
    const suggestionText = suggestions.slice(0, 3).join(', ');
    showFlashMessage(`Did you mean: ${suggestionText}?`, 'info');
}

// Show/hide loading overlay
function showLoading(show) {
    if (show) {
        loadingOverlay.classList.remove('hidden');
    } else {
        loadingOverlay.classList.add('hidden');
    }
}

// Show flash message
function showFlashMessage(message, type = 'info') {
    const flashContainer = document.getElementById('flash-messages');
    
    const colors = {
        success: 'bg-green-100 border-green-400 text-green-700',
        error: 'bg-red-100 border-red-400 text-red-700',
        warning: 'bg-yellow-100 border-yellow-400 text-yellow-700',
        info: 'bg-blue-100 border-blue-400 text-blue-700'
    };
    
    const icons = {
        success: 'fas fa-check-circle',
        error: 'fas fa-exclamation-circle',
        warning: 'fas fa-exclamation-triangle',
        info: 'fas fa-info-circle'
    };
    
    const flashDiv = document.createElement('div');
    flashDiv.className = `${colors[type]} border px-4 py-3 rounded-lg shadow-lg max-w-sm`;
    flashDiv.innerHTML = `
        <div class="flex items-center">
            <i class="${icons[type]} mr-2"></i>
            <span>${message}</span>
            <button class="ml-auto" onclick="this.parentElement.parentElement.remove()">
                <i class="fas fa-times"></i>
            </button>
        </div>
    `;
    
    flashContainer.appendChild(flashDiv);
    
    // Auto-remove after 5 seconds
    setTimeout(() => {
        if (flashDiv.parentNode) {
            flashDiv.remove();
        }
    }, 5000);
}

// Debounce function for input handling
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Close suggestions when clicking outside
document.addEventListener('click', function(e) {
    if (!movieInput.contains(e.target)) {
        hideSuggestions();
    }
});
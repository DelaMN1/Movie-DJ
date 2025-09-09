// Welcome animation and genre selection logic
console.log('🎬 Welcome.js loaded!');

// Global variables
let datasetLoaded = true; // Always true now with sample data
let currentMovies = [];

// Initialize app on DOM content loaded
document.addEventListener('DOMContentLoaded', function() {
    console.log('🚀 DOM Content Loaded - Initializing app...');
    initializeApp();
});

function initializeApp() {
    console.log('🎯 Initializing app...');
    // Check if user just logged in
    const urlParams = new URLSearchParams(window.location.search);
    const justLoggedIn = urlParams.get('welcome') === 'true';
    
    console.log('📋 URL params:', { justLoggedIn, urlParams: urlParams.toString() });
    
    if (justLoggedIn) {
        // Show welcome animation and wait for user interaction
        console.log('✨ Showing welcome animation...');
        showWelcomeAnimation();
    } else {
        // Skip to main content immediately
        console.log('⏭️ Skipping to main content...');
        showMainContent();
    }
}

function showWelcomeAnimation() {
    const welcomeOverlay = document.getElementById('welcome-overlay');
    console.log('🎬 Showing welcome animation...', welcomeOverlay);
    
    if (!welcomeOverlay) {
        console.error('❌ Welcome overlay not found!');
        return;
    }
    
    welcomeOverlay.classList.remove('hidden');
    welcomeOverlay.style.display = 'flex';
    
    // Add click handler to the discover button
    const discoverBtn = document.getElementById('discover-btn');
    const skipBtn = document.getElementById('skip-welcome');
    
    console.log('🔍 Looking for buttons:', { discoverBtn, skipBtn });
    
    if (discoverBtn) {
        console.log('✅ Discover button found, adding event listener...');
        
        // Remove any existing listeners first
        discoverBtn.replaceWith(discoverBtn.cloneNode(true));
        const newDiscoverBtn = document.getElementById('discover-btn');
        
        newDiscoverBtn.addEventListener('click', function(e) {
            e.preventDefault();
            e.stopPropagation();
            console.log('🚀 Discover button clicked! Transitioning to genres...');
            
            // Use the smooth transition function
            transitionToGenreSelection();
        });
    } else {
        console.error('❌ Discover button not found!');
        // Let's see what buttons are actually available
        const allButtons = document.querySelectorAll('button');
        console.log('🔍 All buttons found:', allButtons);
    }
    
    // Add skip button functionality
    if (skipBtn) {
        skipBtn.addEventListener('click', function(e) {
            e.preventDefault();
            e.stopPropagation();
            console.log('⏭️ Skip button clicked, going to main content...');
            
            // Hide welcome overlay immediately
            welcomeOverlay.classList.add('hidden');
            welcomeOverlay.style.display = 'none';
            
            // Show main content directly
            showMainContent();
        });
    }
}

function transitionToGenreSelection() {
    const welcomeOverlay = document.getElementById('welcome-overlay');
    const genreSelection = document.getElementById('genre-selection');
    
    console.log('🎭 Starting transition to genre selection...');
    
    // Add fade out animation to welcome overlay
    welcomeOverlay.classList.add('animate__animated', 'animate__fadeOut');
    
    // Wait for fade out to complete, then show genre selection
    setTimeout(() => {
        // Hide welcome overlay
        welcomeOverlay.classList.add('hidden');
        welcomeOverlay.style.display = 'none';
        
        // Show genre selection with fade in animation
        genreSelection.classList.remove('hidden');
        genreSelection.style.display = 'flex';
        genreSelection.classList.add('animate__animated', 'animate__fadeIn');
        
        // Load genres with TMDB images
        loadGenres();
        
        console.log('✅ Genre selection now visible');
    }, 800); // Match the fadeOut animation duration
}

function showGenreSelection() {
    console.log('🎭 showGenreSelection called');
    const genreSelection = document.getElementById('genre-selection');
    const genreGrid = document.getElementById('genre-grid');
    
    if (!genreSelection) {
        console.error('❌ Genre selection element not found!');
        return;
    }
    
    if (!genreGrid) {
        console.error('❌ Genre grid element not found!');
        return;
    }
    
    console.log('✅ Showing genre selection...');
    genreSelection.classList.remove('hidden');
    genreSelection.style.display = 'flex';
    loadGenres();
}

async function loadGenres() {
    const genreGrid = document.getElementById('genre-grid');
    let selectedGenres = new Set();
    
    // Show loading state
    genreGrid.innerHTML = `
        <div class="col-span-full text-center py-8">
            <i class="fas fa-spinner fa-spin text-4xl text-white mb-4"></i>
            <p class="text-white text-lg">Loading movie genres...</p>
        </div>
    `;
    
    try {
        // Fetch genres from TMDB API
        console.log('📡 Fetching genres from /api/genres...');
        const response = await fetch('/api/genres');
        console.log('📊 Response status:', response.status);
        const data = await response.json();
        console.log('📋 Response data:', data);
        
        if (!data.success) {
            throw new Error(data.message || 'Failed to load genres');
        }
        
        // Clear loading state
        genreGrid.innerHTML = '';
        
        // Fallback colors for genres without images
        const fallbackColors = [
            'from-red-500 to-red-600', 'from-blue-500 to-blue-600', 'from-green-500 to-green-600',
            'from-purple-500 to-purple-600', 'from-yellow-500 to-yellow-600', 'from-pink-500 to-pink-600',
            'from-indigo-500 to-indigo-600', 'from-teal-500 to-teal-600', 'from-orange-500 to-orange-600',
            'from-gray-600 to-gray-700', 'from-cyan-500 to-cyan-600', 'from-emerald-500 to-emerald-600'
        ];
        
        const genres = Object.values(data.genres);
        
        genres.forEach((genre, index) => {
            const genreCard = document.createElement('div');
            genreCard.className = `genre-card relative overflow-hidden rounded-xl cursor-pointer transform transition-all duration-300 hover:scale-105 hover:shadow-xl animate__animated animate__fadeInUp bg-gradient-to-br ${fallbackColors[index % fallbackColors.length]}`;
            genreCard.style.animationDelay = `${index * 0.1}s`;
            
            // Create the card content
            const cardContent = `
                ${genre.image_url ? `
                    <div class="absolute inset-0">
                        <img src="${genre.image_url}" alt="${genre.display_name}" class="w-full h-full object-cover">
                        <div class="absolute inset-0 bg-black bg-opacity-40"></div>
                    </div>
                ` : ''}
                <div class="relative z-10 p-6 h-full flex flex-col justify-between text-white">
                    <div class="text-center">
                        <h3 class="text-lg font-bold text-shadow-lg">${genre.display_name}</h3>
                    </div>
                    <div class="absolute top-2 right-2 w-6 h-6 rounded-full border-2 border-white opacity-50 transition-all duration-200">
                        <i class="fas fa-check text-white text-sm opacity-0 transition-all duration-200 absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2"></i>
                    </div>
                </div>
            `;
            
            genreCard.innerHTML = cardContent;
            
            // Add click handler
            genreCard.addEventListener('click', function() {
                const checkbox = this.querySelector('.fa-check');
                const ring = this.querySelector('.w-6');
                
                if (selectedGenres.has(genre.display_name)) {
                    selectedGenres.delete(genre.display_name);
                    this.classList.remove('ring-4', 'ring-white', 'ring-opacity-50');
                    checkbox.style.opacity = '0';
                    ring.style.opacity = '0.5';
                } else {
                    selectedGenres.add(genre.display_name);
                    this.classList.add('ring-4', 'ring-white', 'ring-opacity-50');
                    checkbox.style.opacity = '1';
                    ring.style.opacity = '1';
                }
                
                updateContinueButton(selectedGenres.size);
            });
            
            genreGrid.appendChild(genreCard);
        });
        
        // Setup continue button
        const continueBtn = document.getElementById('continue-btn');
        continueBtn.replaceWith(continueBtn.cloneNode(true)); // Remove existing listeners
        const newContinueBtn = document.getElementById('continue-btn');
        newContinueBtn.addEventListener('click', function() {
            if (selectedGenres.size >= 3) {
                showMainContent(Array.from(selectedGenres));
            }
        });
        
    } catch (error) {
        console.error('❌ Error loading genres:', error);
        
        // Show error state with fallback
        genreGrid.innerHTML = `
            <div class="col-span-full text-center py-8">
                <i class="fas fa-exclamation-triangle text-4xl text-yellow-500 mb-4"></i>
                <p class="text-white text-lg mb-4">Failed to load genres from TMDB</p>
                <button onclick="loadGenres()" class="bg-primary hover:bg-primary-dark text-white px-6 py-2 rounded-lg">
                    Try Again
                </button>
            </div>
        `;
    }
}

function updateContinueButton(count) {
    const continueBtn = document.getElementById('continue-btn');
    const selectedCount = document.getElementById('selected-count');
    
    selectedCount.textContent = `${count} selected`;
    continueBtn.disabled = count < 3;
    
    if (count >= 3) {
        continueBtn.classList.remove('opacity-50', 'cursor-not-allowed');
    } else {
        continueBtn.classList.add('opacity-50', 'cursor-not-allowed');
    }
}

function showMainContent(selectedGenres = []) {
    const genreSelection = document.getElementById('genre-selection');
    const mainContent = document.getElementById('main-content');
    
    if (selectedGenres.length > 0) {
        sessionStorage.setItem('selectedGenres', JSON.stringify(selectedGenres));
    }
    
    // Simple transition
    genreSelection.classList.add('hidden');
    mainContent.classList.remove('hidden');
    mainContent.classList.add('animate__animated', 'animate__fadeIn');
    
    // Initialize the existing functionality
    setTimeout(() => {
        checkAppStatus();
        setupEventListeners();
    }, 100);
}

// Test function to trigger welcome animation
function testWelcomeAnimation() {
    const welcomeOverlay = document.getElementById('welcome-overlay');
    const genreSelection = document.getElementById('genre-selection');
    const mainContent = document.getElementById('main-content');
    
    // Reset all screens
    welcomeOverlay.classList.add('hidden');
    genreSelection.classList.add('hidden');
    mainContent.classList.add('hidden');
    
    // Start animation sequence
    setTimeout(() => {
        showWelcomeAnimation();
        // Now waits for user to click "Let's Go!" button
    }, 100);
}

// Check application status on load
async function checkAppStatus() {
    try {
        const response = await fetch('/status');
        const data = await response.json();
        
        if (data.success) {
            // Only update status card if it exists (i.e., we're in main content)
            const statusCard = document.getElementById('status-card');
            if (statusCard) {
                updateStatusCard(data.status);
            }
            if (data.status.dataset_loaded && data.status.model_trained) {
                datasetLoaded = true;
                loadMovieList();
            }
        }
    } catch (error) {
        console.error('Error checking status:', error);
    }
}

// Update status card display
function updateStatusCard(status) {
    const statusCard = document.getElementById('status-card');
    if (!statusCard) return;
    
    let cardClass = 'card mb-8 ';
    let html = '';
    
    if (status.dataset_loaded && status.model_trained) {
        cardClass += 'bg-green-50 border-green-200';
        html = `
            <div class="flex items-center">
                <i class="fas fa-check-circle text-green-500 mr-3"></i>
                <div>
                    <p class="text-green-800 font-medium">Sample dataset loaded and ready!</p>
                    <p class="text-green-600 text-sm">20 popular movies available for recommendations</p>
                </div>
            </div>
        `;
    } else {
        cardClass += 'bg-blue-50 border-blue-200';
        html = `
            <div class="flex items-center">
                <i class="fas fa-info-circle text-blue-500 mr-3"></i>
                <div>
                    <p class="text-blue-800 font-medium">Ready to get started</p>
                    <p class="text-blue-600 text-sm">Upload a CSV file to begin getting recommendations</p>
                </div>
            </div>
        `;
    }
    
    statusCard.className = cardClass;
    statusCard.innerHTML = html;
}

// Event listeners
function setupEventListeners() {
    // Get elements
    const recommendationForm = document.getElementById('recommendation-form');
    const movieInput = document.getElementById('movie-input');
    
    if (recommendationForm) {
        // Recommendation form submission
        recommendationForm.addEventListener('submit', handleRecommendationRequest);
    }
    
    if (movieInput) {
        // Movie input autocomplete (basic implementation)
        movieInput.addEventListener('input', function(e) {
            // Basic autocomplete functionality could be added here
        });
    }
}

// Placeholder functions that might be called by main.js
function loadMovieList() {
    console.log('📽️ Loading movie list...');
    // This function might be implemented in main.js
}

function handleRecommendationRequest(e) {
    console.log('🎯 Handling recommendation request...');
    // This function might be implemented in main.js
}

console.log('✅ Welcome.js fully loaded!');

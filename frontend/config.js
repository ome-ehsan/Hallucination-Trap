// Configuration for HTrap Frontend

const CONFIG = {
    // FastAPI Backend URL
    API_BASE_URL: 'http://localhost:8000',

    // Alternative configurations for different environments
    // Uncomment the appropriate one for your setup:

    // Development (local)
    // API_BASE_URL: 'http://localhost:8000',

    // Production (update with your actual domain)
    // API_BASE_URL: 'https://your-domain.com',

    // Docker setup
    // API_BASE_URL: 'http://backend:8000',

    // API Endpoints
    ENDPOINTS: {
        ANALYZE: '/analyze',
        ROOT: '/'
    },

    // UI Settings
    MAX_INPUT_HEIGHT: 200, // pixels
    TYPING_DELAY: 500, // milliseconds

    // Score formatting
    SCORE_DECIMALS: 0, // Number of decimal places for confidence score
};

// Export for use in other scripts
if (typeof module !== 'undefined' && module.exports) {
    module.exports = CONFIG;
}
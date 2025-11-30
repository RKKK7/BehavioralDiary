// API Configuration
const API_BASE_URL = 'http://localhost:5000/api';

// API Endpoints
const API_ENDPOINTS = {
    // Authentication
    register: `${API_BASE_URL}/register`,
    login: `${API_BASE_URL}/login`,
    logout: `${API_BASE_URL}/logout`,
    checkAuth: `${API_BASE_URL}/check-auth`,
    
    // Diary Entries
    entries: `${API_BASE_URL}/entries`,
    getEntry: (id) => `${API_BASE_URL}/entries/${id}`,
    deleteEntry: (id) => `${API_BASE_URL}/entries/${id}`,
    
    // Behavioral Data
    behavioralData: `${API_BASE_URL}/behavioral-data`,
    behavioralStats: `${API_BASE_URL}/behavioral-data/stats`,
    authenticateBehavior: `${API_BASE_URL}/authenticate-behavior`,
    
    // Utility
    health: `${API_BASE_URL}/health`,
};

// Fetch helper with credentials
async function apiFetch(url, options = {}) {
    const defaultOptions = {
        credentials: 'include',
        headers: {
            'Content-Type': 'application/json',
        },
    };
    
    const response = await fetch(url, { ...defaultOptions, ...options });
    return response;
}
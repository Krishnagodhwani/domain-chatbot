console.log('=== API.JS LOADED ===');

// API Configuration
const API_URL = 'http://localhost:8000';

// Get auth token from localStorage
function getToken() {
    return localStorage.getItem('token');
}

// Check if user is logged in
function isLoggedIn() {
    return !!getToken();
}

// API Client with error handling
async function apiClient(endpoint, options = {}) {
    const url = `${API_URL}${endpoint}`;
    
    const headers = {
        'Content-Type': 'application/json',
        ...(getToken() && { 'Authorization': `Bearer ${getToken()}` }),
        ...options.headers
    };

    console.log('API Call:', url, options.method || 'GET');

    try {
        const response = await fetch(url, {
            ...options,
            headers
        });

        console.log('API Response:', response.status);

        if (response.status === 401) {
            console.log('Unauthorized, redirecting to login...');
            localStorage.removeItem('token');
            localStorage.removeItem('user');
            window.location.href = 'index.html';
            return;
        }

        if (!response.ok) {
            const errorText = await response.text();
            console.error('API Error:', errorText);
            throw new Error(`API error: ${response.status}`);
        }

        return await response.json();
    } catch (error) {
        console.error('API Error:', error);
        throw error;
    }
}

// Chat API
const chatApi = {
    sendMessage: async (message, domain) => {
        return await apiClient('/chat', {
            method: 'POST',
            body: JSON.stringify({ message, domain })
        });
    },
    
    getDomains: async () => {
        return await apiClient('/chat/domains');
    },
    
    clearHistory: async (domain) => {
        return await apiClient(`/chat/${domain}/clear`, {
            method: 'POST'
        });
    }
};

// Logout function
function logout() {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    window.location.href = 'index.html';
}
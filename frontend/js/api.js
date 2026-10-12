// API Configuration
const API_BASE_URL = 'http://localhost:5000/api';

// API Helper Functions
const api = {
    async request(endpoint, method = 'GET', data = null) {
        const options = {
            method,
            headers: {
                'Content-Type': 'application/json',
            }
        };
        
        if (data) {
            options.body = JSON.stringify(data);
        }
        
        try {
            const response = await fetch(`${API_BASE_URL}${endpoint}`, options);
            const result = await response.json();
            
            if (!response.ok) {
                throw new Error(result.error || 'API Error');
            }
            
            return result;
        } catch (error) {
            console.error('API Error:', error);
            throw error;
        }
    },
    
    // Auth endpoints
    auth: {
        register(username, email, password, fullName) {
            return api.request('/auth/register', 'POST', {
                username,
                email,
                password,
                full_name: fullName
            });
        },
        
        login(username, password) {
            return api.request('/auth/login', 'POST', {
                username,
                password
            });
        }
    },
    
    // Movies endpoints
    movies: {
        getAll(type = null, genreId = null, title = null) {
            let endpoint = '/movies/';
            const params = [];
            if (type) params.push(`type=${type}`);
            if (genreId) params.push(`genre_id=${genreId}`);
            if (title) params.push(`title=${title}`);
            if (params.length) endpoint += '?' + params.join('&');
            return api.request(endpoint);
        },
        
        getById(mediaId) {
            return api.request(`/movies/${mediaId}`);
        },

        getExternal(mediaId) {
            return api.request(`/movies/${mediaId}/external`);
        },
        
        addToWatchlist(userId, mediaId, status = 'wishlist') {
            return api.request('/movies/watchlist/add', 'POST', {
                user_id: userId,
                media_id: mediaId,
                status
            });
        },
        
        getWatchlist(userId, status = null) {
            let endpoint = `/movies/watchlist/${userId}`;
            if (status) endpoint += `?status=${status}`;
            return api.request(endpoint);
        },
        
        rateMedia(watchlistId, rating, review = null) {
            return api.request(`/movies/watchlist/${watchlistId}/rate`, 'PUT', {
                rating,
                review
            });
        },
        
        removeFromWatchlist(watchlistId) {
            return api.request(`/movies/watchlist/${watchlistId}`, 'DELETE');
        },
        
        getGenres() {
            return api.request('/movies/genres');
        },
        
        addSampleMedia() {
            return api.request('/movies/add-sample', 'POST');
        }
    },
    
    // Users endpoints
    users: {
        getProfile(userId) {
            return api.request(`/users/${userId}`);
        },
        
        updateProfile(userId, data) {
            return api.request(`/users/${userId}`, 'PUT', data);
        },
        
        search(query) {
            return api.request(`/users/search?q=${encodeURIComponent(query)}`);
        }
    },
    
    // Recommendations endpoints
    recommendations: {
        getRecommendations(userId) {
            return api.request(`/recommendations/user/${userId}`);
        },
        
        generateRecommendations(userId) {
            return api.request('/recommendations/generate', 'POST', {
                user_id: userId
            });
        }
    },
    
    // Social endpoints
    social: {
        connectUser(userId1, userId2) {
            return api.request('/social/connect', 'POST', {
                user_id_1: userId1,
                user_id_2: userId2
            });
        },
        
        getConnections(userId) {
            return api.request(`/social/connections/${userId}`);
        },
        
        findSimilarUsers(userId) {
            return api.request(`/social/similar-interests/${userId}`);
        }
    }
};

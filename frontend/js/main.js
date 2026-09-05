// Main app functions
const app = {
    currentUser: null,
    
    init() {
        const user = localStorage.getItem('currentUser');
        if (!user) {
            window.location.href = '../index.html';
            return;
        }
        
        this.currentUser = JSON.parse(user);
        this.setupNavbar();
        this.loadAllMedia();
    },
    
    setupNavbar() {
        const navbar = document.querySelector('.navbar');
        if (navbar) {
            const userInfo = navbar.querySelector('.user-info');
            if (userInfo) {
                userInfo.innerHTML = `
                    <span>Welcome, <strong>${this.currentUser.username}</strong></span>
                    <button onclick="app.logout()" class="btn">Logout</button>
                `;
            }
        }
    },
    
    async loadAllMedia() {
        try {
            const media = await api.movies.getAll();
            this.displayMedia(media);
        } catch (error) {
            console.error('Error loading media:', error);
        }
    },
    
    displayMedia(mediaList) {
        const container = document.getElementById('allMediaContainer');
        if (!container) return;
        
        if (!mediaList || mediaList.length === 0) {
            container.innerHTML = '<p>No media found. <button onclick="api.movies.addSampleMedia().then(() => app.loadAllMedia())">Add Sample Data</button></p>';
            return;
        }
        
        container.innerHTML = mediaList.map(media => `
            <div class="media-item">
                <h4>${media.title}</h4>
                <p>${media.description || 'No description'}</p>
                <div class="media-item-meta">
                    <span>${media.type}</span>
                    <span>${media.release_year || 'N/A'}</span>
                </div>
                <div style="margin-top: 10px; display: flex; gap: 10px;">
                    <button onclick="app.addToWatchlist(${media.id}, 'watched')" class="btn" style="flex: 1; padding: 8px; background: #27ae60;">Watched</button>
                    <button onclick="app.addToWatchlist(${media.id}, 'wishlist')" class="btn" style="flex: 1; padding: 8px; background: #3498db;">Wishlist</button>
                </div>
            </div>
        `).join('');
    },
    
    async addToWatchlist(mediaId, status) {
        try {
            await api.movies.addToWatchlist(this.currentUser.id, mediaId, status);
            alert(`Added to ${status}!`);
        } catch (error) {
            alert('Error: ' + error.message);
        }
    },
    
    logout() {
        localStorage.removeItem('currentUser');
        window.location.href = '../index.html';
    }
};

// Initialize when page loads
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => app.init());
} else {
    app.init();
}

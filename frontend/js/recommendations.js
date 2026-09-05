// Recommendations Functions
const recommendations = {
    currentUserId: null,
    
    init() {
        const user = JSON.parse(localStorage.getItem('currentUser'));
        if (!user) {
            window.location.href = '../index.html';
            return;
        }
        this.currentUserId = user.id;
    },
    
    async generateRecommendations() {
        try {
            const result = await api.recommendations.generateRecommendations(this.currentUserId);
            this.displayRecommendations(result.recommendations);
        } catch (error) {
            alert('Error generating recommendations: ' + error.message);
        }
    },
    
    async loadRecommendations() {
        try {
            const recs = await api.recommendations.getRecommendations(this.currentUserId);
            this.displayRecommendations(recs);
        } catch (error) {
            console.error('Error loading recommendations:', error);
        }
    },
    
    displayRecommendations(recs) {
        const container = document.getElementById('recommendationsContainer');
        
        if (!container) return;
        
        if (!recs || recs.length === 0) {
            container.innerHTML = `
                <p style="text-align: center; color: #999; margin-bottom: 20px;">No recommendations yet. Add movies to your watchlist to get started!</p>
                <button onclick="recommendations.generateRecommendations()" class="btn btn-primary">Generate Recommendations</button>
            `;
            return;
        }
        
        container.innerHTML = recs.map(rec => `
            <div class="recommendation-item">
                <h4>${rec.media.title}</h4>
                <p>${rec.media.description || 'No description'}</p>
                <div style="margin-top: 10px;">
                    <span class="recommendation-score">Score: ${rec.score}/20</span>
                    <p style="font-size: 12px; color: #666; margin-top: 8px;">${rec.reason}</p>
                </div>
                <div style="margin-top: 10px;">
                    <button onclick="recommendations.addToWatchlist(${rec.media.id})" class="btn btn-primary" style="padding: 8px; font-size: 12px;">Add to Watchlist</button>
                </div>
            </div>
        `).join('');
    },
    
    async addToWatchlist(mediaId) {
        try {
            await api.movies.addToWatchlist(this.currentUserId, mediaId, 'wishlist');
            alert('Added to wishlist!');
        } catch (error) {
            alert('Error: ' + error.message);
        }
    }
};

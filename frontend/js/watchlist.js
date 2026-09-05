// Watchlist Management Functions
const watchlist = {
    currentUserId: null,
    
    init() {
        const user = JSON.parse(localStorage.getItem('currentUser'));
        if (!user) {
            window.location.href = '../index.html';
            return;
        }
        this.currentUserId = user.id;
        this.loadWatchlist();
    },
    
    async loadWatchlist() {
        try {
            const watched = await api.movies.getWatchlist(this.currentUserId, 'watched');
            const wishlist = await api.movies.getWatchlist(this.currentUserId, 'wishlist');
            
            this.displayWatchlist(watched, 'watched');
            this.displayWatchlist(wishlist, 'wishlist');
        } catch (error) {
            console.error('Error loading watchlist:', error);
        }
    },
    
    displayWatchlist(items, status) {
        const containerId = `${status}Container`;
        const container = document.getElementById(containerId);
        
        if (!container) return;
        
        if (!items || items.length === 0) {
            container.innerHTML = `<p style="text-align: center; color: #999;">No ${status} items yet</p>`;
            return;
        }
        
        container.innerHTML = items.map(item => `
            <div class="media-item">
                <h4>${item.media.title}</h4>
                <p>${item.media.description || 'No description'}</p>
                <div class="media-item-meta">
                    <span>${item.media.type}</span>
                    <span>${item.media.release_year || 'N/A'}</span>
                </div>
                ${item.rating ? `<div><strong>Rating:</strong> ${item.rating}/10</div>` : ''}
                ${item.review ? `<div><strong>Review:</strong> ${item.review}</div>` : ''}
                <div style="margin-top: 10px; display: flex; gap: 10px;">
                    <button onclick="watchlist.removeItem(${item.id})" class="btn" style="flex: 1; padding: 8px; background: #e74c3c;">Remove</button>
                    ${status === 'watched' ? `<button onclick="watchlist.editRating(${item.id}, ${item.rating || 0}, '${item.review || ''}')" class="btn" style="flex: 1; padding: 8px; background: #3498db;">Edit Rating</button>` : ''}
                </div>
            </div>
        `).join('');
    },
    
    async removeItem(watchlistId) {
        try {
            await api.movies.removeFromWatchlist(watchlistId);
            this.loadWatchlist();
        } catch (error) {
            alert('Error removing item: ' + error.message);
        }
    },
    
    editRating(watchlistId, currentRating, currentReview) {
        const newRating = prompt('Enter rating (0-10):', currentRating);
        if (newRating === null) return;
        
        const newReview = prompt('Enter review (optional):', currentReview);
        
        try {
            api.movies.rateMedia(watchlistId, parseFloat(newRating), newReview || null);
            this.loadWatchlist();
        } catch (error) {
            alert('Error updating rating: ' + error.message);
        }
    }
};

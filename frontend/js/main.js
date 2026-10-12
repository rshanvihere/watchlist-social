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
            await this.displayMedia(media);
        } catch (error) {
            console.error('Error loading media:', error);
        }
    },
    
    formatExternalRatings(externalData) {
        const ratings = externalData?.external?.ratings || [];
        if (!ratings.length) return '';

        const mapped = ratings
            .filter(r => r && r.source && r.value)
            .slice(0, 4)
            .map(r => `<div class="external-source-badge"><span>${r.source}</span><strong>${r.value}</strong></div>`)
            .join('');

        return mapped ? `<div class="media-rating-block">${mapped}</div>` : '';
    },

    formatExternalAwards(externalData) {
        const awards = externalData?.awards?.parsed || externalData?.external?.awards_parsed || [];
        if (!awards.length) return '';

        const awardEntries = awards
            .slice(0, 2)
            .map((award) => {
                if (award.result === 'wins_and_nominations') {
                    const count = award.count || {};
                    return `<div class="award-line"><strong>🏆</strong> ${count.wins || 0} wins, ${count.nominations || 0} nominations</div>`;
                }

                const countText = typeof award.count === 'number'
                    ? `${award.count}`
                    : 'Award';
                const yearText = award.year ? ` (${award.year})` : '';
                const action = award.result === 'won' ? 'won' : (award.result === 'nominated' ? 'nominated' : 'recognized');
                return `<div class="award-line"><strong>🏆</strong> ${award.award || 'Award'}${yearText}: ${action} ${countText}</div>`;
            })
            .join('');

        return awardEntries ? `<div class="media-awards">${awardEntries}</div>` : '';
    },

    formatExternalProviders(externalData) {
        const providers = externalData?.external?.providers || [];
        if (!providers.length) return '';

        const providerTags = providers
            .slice(0, 4)
            .map(p => `<span class="provider-pill">${p.name}</span>`)
            .join('');

        return providerTags ? `<div class="provider-row">${providerTags}</div>` : '';
    },

    async displayMedia(mediaList) {
        const container = document.getElementById('allMediaContainer');
        if (!container) return;
        
        if (!mediaList || mediaList.length === 0) {
            container.innerHTML = '<p>No media found. <button onclick="api.movies.addSampleMedia().then(() => app.loadAllMedia())">Add Sample Data</button></p>';
            return;
        }

        container.innerHTML = mediaList.map(media => `
            <div class="media-item" data-media-id="${media.id}">
                <h4>${media.title}</h4>
                <p>${media.description || 'No description'}</p>
                <div class="media-item-meta">
                    <span>${media.type}</span>
                    <span>${media.release_year || 'N/A'}</span>
                </div>
                <div class="media-external-section"></div>
                <div style="margin-top: 10px; display: flex; gap: 10px;">
                    <button onclick="app.addToWatchlist(${media.id}, 'watched')" class="btn" style="flex: 1; padding: 8px; background: #27ae60;">Watched</button>
                    <button onclick="app.addToWatchlist(${media.id}, 'wishlist')" class="btn" style="flex: 1; padding: 8px; background: #3498db;">Wishlist</button>
                </div>
            </div>
        `).join('');

        await Promise.all(mediaList.map(async (media) => {
            try {
                const detail = await api.movies.getExternal(media.id);
                const card = container.querySelector(`[data-media-id="${media.id}"] .media-external-section`);
                if (!card) return;

                const ratingHtml = this.formatExternalRatings(detail);
                const awardHtml = this.formatExternalAwards(detail);
                const providerHtml = this.formatExternalProviders(detail);
                const merged = `${ratingHtml}${awardHtml}${providerHtml}`;
                card.innerHTML = merged || '<div class="media-external-empty">No external ratings, awards, or streaming data found.</div>';
            } catch (error) {
                console.warn(`No external metadata for media ${media.id}:`, error);
            }
        }));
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

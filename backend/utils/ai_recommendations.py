from models import Media, Watchlist

def generate_recommendations(user_id, watched, wishlist, num_recommendations=10):
    """
    Generate AI-powered recommendations based on user's watched movies and genres.
    Algorithm:
    1. Extract genres from watched movies (weight = 2.0)
    2. Extract genres from wishlist (weight = 1.5)
    3. Score all available media based on genre matches
    4. Exclude media already in watchlist
    5. Return top N recommendations
    """
    
    try:
        all_media = Media.query.all()
        
        excluded_ids = [w.media_id for w in watched] + [w.media_id for w in wishlist]
        
        watched_genres = {}
        wishlist_genres = {}
        
        for w in watched:
            for genre in w.media.genres:
                genre_name = genre.name
                watched_genres[genre_name] = watched_genres.get(genre_name, 0) + 1
        
        for w in wishlist:
            for genre in w.media.genres:
                genre_name = genre.name
                wishlist_genres[genre_name] = wishlist_genres.get(genre_name, 0) + 1
        
        recommendations = []
        
        for media in all_media:
            if media.id in excluded_ids:
                continue
            
            score = 0
            reason_parts = []
            
            media_genres = {g.name for g in media.genres}
            
            for genre_name in media_genres:
                if genre_name in watched_genres:
                    score += watched_genres[genre_name] * 2.0
                    reason_parts.append(f"{genre_name} ({watched_genres[genre_name]} watched)")
            
            for genre_name in media_genres:
                if genre_name in wishlist_genres and genre_name not in watched_genres:
                    score += wishlist_genres[genre_name] * 1.5
                    reason_parts.append(f"{genre_name} (in wishlist)")
            
            watched_types = {w.media.type for w in watched + wishlist}
            if media.type in watched_types and score == 0:
                score += 0.5
                reason_parts.append(f"Similar media type ({media.type})")
            
            if score > 0:
                reason = f"Matches: {', '.join(reason_parts[:3])}"
                recommendations.append({
                    'media_id': media.id,
                    'title': media.title,
                    'score': round(score, 2),
                    'reason': reason
                })
        
        recommendations = sorted(recommendations, key=lambda x: x['score'], reverse=True)
        return recommendations[:num_recommendations]
    
    except Exception as e:
        print(f"Error generating recommendations: {str(e)}")
        return []

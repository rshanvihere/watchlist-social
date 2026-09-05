from models import Media, Watchlist, MediaRating, BoxOffice, CountryBoxOffice

def generate_ai_review_summary(review_type, score):
    """
    Generate AI-powered summary of reviews based on ratings.
    review_type: 'critics' or 'audience'
    score: rating out of 100
    """
    
    if review_type == 'critics':
        if score >= 90:
            return "Critics unanimously praise this masterpiece. Outstanding cinematography, direction, and storytelling."
        elif score >= 80:
            return "Critics highly recommend this film. Excellent performances and compelling narrative."
        elif score >= 70:
            return "Generally positive reviews. Good execution with some minor flaws."
        elif score >= 60:
            return "Mixed to positive reviews. Entertaining but has some issues."
        elif score >= 50:
            return "Mixed reviews from critics. Some praise its effort, others find it mediocre."
        elif score >= 40:
            return "Mostly negative reviews. Critics found significant issues with the film."
        else:
            return "Highly negative reception from critics. Generally considered a disappointment."
    
    elif review_type == 'audience':
        if score >= 90:
            return "Audiences absolutely love this! Highly entertaining with near-universal appeal."
        elif score >= 80:
            return "Audiences enjoy this film. Great entertainment value and engaging plot."
        elif score >= 70:
            return "Most audiences like it. Generally well-received with good entertainment factor."
        elif score >= 60:
            return "Audiences have a favorable view. Some love it, others found it just okay."
        elif score >= 50:
            return "Mixed audience reception. Some find it enjoyable, others feel it's average."
        elif score >= 40:
            return "Many audiences found this disappointing. Several negative reviews."
        else:
            return "Poor audience reception. Majority of viewers did not enjoy it."
    
    return "No summary available"

def generate_recommendations(user_id, watched, wishlist, num_recommendations=10):
    """
    Generate AI-powered recommendations based on user's watched movies and genres.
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

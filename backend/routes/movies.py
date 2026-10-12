import json
from flask import Blueprint, request, jsonify
from models import db, Media, Genre, Watchlist, User, MediaRating, BoxOffice, CountryBoxOffice, MediaAward
from utils.validators import validate_rating
from utils.ai_recommendations import generate_ai_review_summary
from utils.external_media import get_media_external_data
from datetime import datetime

movies_bp = Blueprint('movies', __name__)

@movies_bp.route('/', methods=['GET'])
def get_all_media():
    try:
        media_type = request.args.get('type')
        genre_id = request.args.get('genre_id')
        title = request.args.get('title')
        
        query = Media.query
        
        if media_type:
            query = query.filter_by(type=media_type)
        
        if genre_id:
            query = query.join(Media.genres).filter(Genre.id == genre_id)
        
        if title:
            query = query.filter(Media.title.ilike(f'%{title}%'))
        
        media = query.all()
        return jsonify([m.to_dict() for m in media]), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@movies_bp.route('/<int:media_id>', methods=['GET'])
def get_media(media_id):
    try:
        media = Media.query.get(media_id)
        
        if not media:
            return jsonify({'error': 'Media not found'}), 404
        
        return jsonify(media.to_dict()), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Get media with detailed ratings and box office
@movies_bp.route('/<int:media_id>/details', methods=['GET'])
def get_media_details(media_id):
    try:
        media = Media.query.get(media_id)
        
        if not media:
            return jsonify({'error': 'Media not found'}), 404
        
        media_dict = media.to_dict()
        
        # Get ratings with AI summaries
        if media.ratings:
            ratings_dict = media.ratings.to_dict()
            if not ratings_dict.get('ai_critics_summary') and ratings_dict.get('rotten_tomatoes_critics'):
                ratings_dict['ai_critics_summary'] = generate_ai_review_summary('critics', ratings_dict['rotten_tomatoes_critics'])
            if not ratings_dict.get('ai_audience_summary') and ratings_dict.get('rotten_tomatoes_audience'):
                ratings_dict['ai_audience_summary'] = generate_ai_review_summary('audience', ratings_dict['rotten_tomatoes_audience'])
            media_dict['ratings'] = ratings_dict
        
        if media.awards:
            media_dict['awards'] = media.awards.to_dict()
        
        if media.box_office:
            media_dict['box_office'] = media.box_office.to_dict()
        
        return jsonify(media_dict), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@movies_bp.route('/<int:media_id>/external', methods=['GET'])
def get_media_external(media_id):
    try:
        media = Media.query.get(media_id)
        if not media:
            return jsonify({'error': 'Media not found'}), 404

        external = get_media_external_data(media)

        # Save ratings if available
        ratings_list = external.get('ratings', []) or []
        imdb_rating = None
        rotten_critics = None
        rotten_audience = None

        for rating in ratings_list:
            source = (rating.get('source') or '').lower()
            value = rating.get('value')
            if not value:
                continue
            try:
                if 'internet movie database' in source or 'imdb' in source:
                    imdb_rating = float(value.split('/')[0])
                elif 'rotten tomatoes' in source:
                    if '%' in value:
                        rotten_critics = float(value.strip().replace('%', ''))
                    else:
                        rotten_critics = float(value)
                elif 'metacritic' in source:
                    pass
            except Exception:
                pass

        existing_rating = MediaRating.query.filter_by(media_id=media_id).first()
        if existing_rating:
            if imdb_rating is not None:
                existing_rating.imdb_rating = imdb_rating
            if rotten_critics is not None:
                existing_rating.rotten_tomatoes_critics = rotten_critics
            db.session.commit()
            saved_rating = existing_rating
        elif any([imdb_rating, rotten_critics, rotten_audience]):
            new_rating = MediaRating(
                media_id=media_id,
                imdb_rating=imdb_rating,
                rotten_tomatoes_critics=rotten_critics,
                rotten_tomatoes_audience=rotten_audience,
            )
            db.session.add(new_rating)
            db.session.commit()
            saved_rating = new_rating
        else:
            saved_rating = existing_rating

        # Save awards if available
        awards_raw = external.get('awards_raw')
        awards_parsed = external.get('awards_parsed') or []
        if awards_raw or awards_parsed:
            notable_awards = []
            for item in awards_parsed[:10]:
                if item.get('award') and item.get('award') != 'Award':
                    label = item.get('award')
                    if item.get('result') == 'won':
                        notable_awards.append(f"{label} - won {item.get('count')}" if isinstance(item.get('count'), int) else f"{label} - won")
                    elif item.get('result') == 'nominated':
                        notable_awards.append(f"{label} - nominated {item.get('count')}" if isinstance(item.get('count'), int) else f"{label} - nominated")
                    elif isinstance(item.get('count'), dict):
                        notable_awards.append(f"{label} - {item['count'].get('wins')} wins, {item['count'].get('nominations')} nominations")
            existing_award = MediaAward.query.filter_by(media_id=media_id).first()
            payload = json.dumps(awards_parsed) if awards_parsed else None
            award_summary = '\n'.join(notable_awards)
            if existing_award:
                existing_award.raw_text = awards_raw
                existing_award.parsed_summary = payload
                existing_award.notable_awards = award_summary
                db.session.commit()
            else:
                new_award = MediaAward(
                    media_id=media_id,
                    raw_text=awards_raw,
                    parsed_summary=payload,
                    notable_awards=award_summary,
                )
                db.session.add(new_award)
                db.session.commit()

        response = {
            'external': external,
            'saved_ratings': saved_rating.to_dict() if saved_rating else None,
        }
        if awards_raw or awards_parsed:
            response['awards'] = {
                'raw': awards_raw,
                'parsed': awards_parsed,
            }
        return jsonify(response), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# Get country-wise box office for a user's country
@movies_bp.route('/<int:media_id>/box-office/country/<int:user_id>', methods=['GET'])
def get_country_box_office(media_id, user_id):
    try:
        user = User.query.get(user_id)
        if not user or not user.country:
            return jsonify({'error': 'User not found or country not set'}), 404
        
        media = Media.query.get(media_id)
        if not media:
            return jsonify({'error': 'Media not found'}), 404
        
        country_box_office = CountryBoxOffice.query.filter_by(
            media_id=media_id,
            country_name=user.country
        ).first()
        
        if not country_box_office:
            return jsonify({'message': 'No box office data available for your country'}), 404
        
        return jsonify(country_box_office.to_dict()), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Get all country box office data for a media
@movies_bp.route('/<int:media_id>/box-office/all-countries', methods=['GET'])
def get_all_country_box_office(media_id):
    try:
        media = Media.query.get(media_id)
        if not media:
            return jsonify({'error': 'Media not found'}), 404
        
        country_data = CountryBoxOffice.query.filter_by(media_id=media_id).all()
        
        return jsonify([c.to_dict() for c in country_data]), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@movies_bp.route('/watchlist/add', methods=['POST'])
def add_to_watchlist():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        media_id = data.get('media_id')
        status = data.get('status', 'wishlist')
        
        if not user_id or not media_id:
            return jsonify({'error': 'Missing user_id or media_id'}), 400
        
        if status not in ['watched', 'wishlist']:
            return jsonify({'error': 'Status must be watched or wishlist'}), 400
        
        user = User.query.get(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        media = Media.query.get(media_id)
        if not media:
            return jsonify({'error': 'Media not found'}), 404
        
        existing = Watchlist.query.filter_by(user_id=user_id, media_id=media_id).first()
        if existing:
            return jsonify({'error': 'Already in watchlist'}), 400
        
        watchlist_item = Watchlist(
            user_id=user_id,
            media_id=media_id,
            status=status,
            watched_date=datetime.utcnow() if status == 'watched' else None
        )
        
        db.session.add(watchlist_item)
        db.session.commit()
        
        return jsonify({
            'message': 'Added to watchlist',
            'watchlist': watchlist_item.to_dict()
        }), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@movies_bp.route('/watchlist/<int:user_id>', methods=['GET'])
def get_watchlist(user_id):
    try:
        status = request.args.get('status')
        
        user = User.query.get(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        query = Watchlist.query.filter_by(user_id=user_id)
        
        if status:
            query = query.filter_by(status=status)
        
        watchlist = query.all()
        return jsonify([item.to_dict() for item in watchlist]), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@movies_bp.route('/watchlist/<int:watchlist_id>/rate', methods=['PUT'])
def rate_media(watchlist_id):
    try:
        data = request.get_json()
        
        watchlist_item = Watchlist.query.get(watchlist_id)
        
        if not watchlist_item:
            return jsonify({'error': 'Watchlist item not found'}), 404
        
        if 'rating' in data:
            if not validate_rating(data['rating']):
                return jsonify({'error': 'Rating must be between 0 and 10'}), 400
            watchlist_item.rating = data['rating']
        
        if 'review' in data:
            watchlist_item.review = data['review']
        
        watchlist_item.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'message': 'Rating updated',
            'watchlist': watchlist_item.to_dict()
        }), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@movies_bp.route('/watchlist/<int:watchlist_id>', methods=['DELETE'])
def remove_from_watchlist(watchlist_id):
    try:
        watchlist_item = Watchlist.query.get(watchlist_id)
        
        if not watchlist_item:
            return jsonify({'error': 'Watchlist item not found'}), 404
        
        db.session.delete(watchlist_item)
        db.session.commit()
        
        return jsonify({'message': 'Removed from watchlist'}), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@movies_bp.route('/genres', methods=['GET'])
def get_genres():
    try:
        genres = Genre.query.all()
        return jsonify([g.to_dict() for g in genres]), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@movies_bp.route('/add-sample', methods=['POST'])
def add_sample_media():
    try:
        sample_media = [
            {'title': 'Breaking Bad', 'description': 'A high school chemistry teacher turned meth kingpin', 'type': 'series', 'release_year': 2008, 'runtime': 47, 'genres': ['Drama', 'Thriller']},
            {'title': 'The Witcher', 'description': 'A lone monster hunter navigates a dangerous world', 'type': 'series', 'release_year': 2019, 'runtime': 60, 'genres': ['Fantasy', 'Adventure']},
            {'title': 'Inception', 'description': 'A thief who steals corporate secrets through dreams', 'type': 'movie', 'release_year': 2010, 'runtime': 148, 'genres': ['Sci-Fi', 'Action']},
            {'title': 'The Notebook', 'description': 'A poor yet passionate young man falls in love', 'type': 'movie', 'release_year': 2004, 'runtime': 123, 'genres': ['Romance', 'Drama']},
            {'title': 'Stranger Things', 'description': 'Young friends witness supernatural events in their town', 'type': 'series', 'release_year': 2016, 'runtime': 50, 'genres': ['Supernatural', 'Drama']},
            {'title': 'Parasite', 'description': 'A poor family schemes to infiltrate a wealthy household', 'type': 'movie', 'release_year': 2019, 'runtime': 132, 'genres': ['Drama', 'Thriller']}
        ]
        
        added_count = 0
        for item in sample_media:
            existing = Media.query.filter_by(title=item['title']).first()
            if not existing:
                media = Media(
                    title=item['title'],
                    description=item['description'],
                    type=item['type'],
                    release_year=item['release_year'],
                    runtime_minutes=item.get('runtime')
                )
                
                for genre_name in item['genres']:
                    genre = Genre.query.filter_by(name=genre_name).first()
                    if genre:
                        media.genres.append(genre)
                
                db.session.add(media)
                added_count += 1
        
        db.session.commit()
        
        return jsonify({'message': f'Added {added_count} sample media items', 'count': added_count}), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# Add media ratings (for admin/testing)
@movies_bp.route('/<int:media_id>/ratings', methods=['POST'])
def add_media_ratings(media_id):
    try:
        data = request.get_json()
        media = Media.query.get(media_id)
        
        if not media:
            return jsonify({'error': 'Media not found'}), 404
        
        existing_rating = MediaRating.query.filter_by(media_id=media_id).first()
        
        if existing_rating:
            existing_rating.imdb_rating = data.get('imdb_rating', existing_rating.imdb_rating)
            existing_rating.imdb_votes = data.get('imdb_votes', existing_rating.imdb_votes)
            existing_rating.rotten_tomatoes_critics = data.get('rotten_tomatoes_critics', existing_rating.rotten_tomatoes_critics)
            existing_rating.rotten_tomatoes_audience = data.get('rotten_tomatoes_audience', existing_rating.rotten_tomatoes_audience)
            existing_rating.critics_consensus = data.get('critics_consensus')
            existing_rating.audience_summary = data.get('audience_summary')
            
            if existing_rating.rotten_tomatoes_critics:
                existing_rating.ai_critics_summary = generate_ai_review_summary('critics', existing_rating.rotten_tomatoes_critics)
            if existing_rating.rotten_tomatoes_audience:
                existing_rating.ai_audience_summary = generate_ai_review_summary('audience', existing_rating.rotten_tomatoes_audience)
            
            db.session.commit()
        else:
            rating = MediaRating(
                media_id=media_id,
                imdb_rating=data.get('imdb_rating'),
                imdb_votes=data.get('imdb_votes'),
                rotten_tomatoes_critics=data.get('rotten_tomatoes_critics'),
                rotten_tomatoes_audience=data.get('rotten_tomatoes_audience'),
                critics_consensus=data.get('critics_consensus'),
                audience_summary=data.get('audience_summary')
            )
            
            if rating.rotten_tomatoes_critics:
                rating.ai_critics_summary = generate_ai_review_summary('critics', rating.rotten_tomatoes_critics)
            if rating.rotten_tomatoes_audience:
                rating.ai_audience_summary = generate_ai_review_summary('audience', rating.rotten_tomatoes_audience)
            
            db.session.add(rating)
            db.session.commit()
        
        return jsonify({
            'message': 'Ratings added successfully',
            'ratings': (existing_rating or rating).to_dict()
        }), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# Add box office data
@movies_bp.route('/<int:media_id>/box-office', methods=['POST'])
def add_box_office(media_id):
    try:
        data = request.get_json()
        media = Media.query.get(media_id)
        
        if not media:
            return jsonify({'error': 'Media not found'}), 404
        
        existing_bo = BoxOffice.query.filter_by(media_id=media_id).first()
        
        if existing_bo:
            existing_bo.worldwide_gross = data.get('worldwide_gross', existing_bo.worldwide_gross)
            existing_bo.domestic_gross = data.get('domestic_gross', existing_bo.domestic_gross)
            existing_bo.international_gross = data.get('international_gross', existing_bo.international_gross)
            existing_bo.production_budget = data.get('production_budget', existing_bo.production_budget)
            existing_bo.net_profit = data.get('net_profit') or (existing_bo.worldwide_gross - (data.get('production_budget') or existing_bo.production_budget))
            existing_bo.release_date = data.get('release_date')
            db.session.commit()
        else:
            box_office = BoxOffice(
                media_id=media_id,
                worldwide_gross=data.get('worldwide_gross'),
                domestic_gross=data.get('domestic_gross'),
                international_gross=data.get('international_gross'),
                production_budget=data.get('production_budget'),
                net_profit=data.get('net_profit'),
                release_date=data.get('release_date')
            )
            db.session.add(box_office)
            db.session.commit()
        
        return jsonify({
            'message': 'Box office data added successfully',
            'box_office': (existing_bo or box_office).to_dict()
        }), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# Add country-wise box office
@movies_bp.route('/<int:media_id>/box-office/country', methods=['POST'])
def add_country_box_office(media_id):
    try:
        data = request.get_json()
        media = Media.query.get(media_id)
        
        if not media:
            return jsonify({'error': 'Media not found'}), 404
        
        country_code = data.get('country_code')
        country_name = data.get('country_name')
        
        if not country_code or not country_name:
            return jsonify({'error': 'Country code and name required'}), 400
        
        existing_country_bo = CountryBoxOffice.query.filter_by(
            media_id=media_id,
            country_code=country_code
        ).first()
        
        if existing_country_bo:
            existing_country_bo.gross_collection = data.get('gross_collection')
            existing_country_bo.net_collection = data.get('net_collection')
            existing_country_bo.release_date = data.get('release_date')
            db.session.commit()
        else:
            country_bo = CountryBoxOffice(
                media_id=media_id,
                country_code=country_code,
                country_name=country_name,
                gross_collection=data.get('gross_collection'),
                net_collection=data.get('net_collection'),
                release_date=data.get('release_date')
            )
            db.session.add(country_bo)
            db.session.commit()
        
        return jsonify({
            'message': 'Country box office data added successfully',
            'country_box_office': (existing_country_bo or country_bo).to_dict()
        }), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

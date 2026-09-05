from flask import Blueprint, request, jsonify
from models import db, Media, Genre, Watchlist, User
from utils.validators import validate_rating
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
            {'title': 'Breaking Bad', 'description': 'A high school chemistry teacher turned meth kingpin', 'type': 'series', 'release_year': 2008, 'genres': ['Drama', 'Thriller', 'Crime']},
            {'title': 'The Witcher', 'description': 'A lone monster hunter navigates a dangerous world', 'type': 'series', 'release_year': 2019, 'genres': ['Fantasy', 'Adventure', 'Action']},
            {'title': 'Inception', 'description': 'A thief who steals corporate secrets through dreams', 'type': 'movie', 'release_year': 2010, 'genres': ['Sci-Fi', 'Action', 'Thriller']},
            {'title': 'The Notebook', 'description': 'A poor yet passionate young man falls in love', 'type': 'movie', 'release_year': 2004, 'genres': ['Romance', 'Drama']},
            {'title': 'Stranger Things', 'description': 'Young friends witness supernatural events in their town', 'type': 'series', 'release_year': 2016, 'genres': ['Supernatural', 'Drama', 'Sci-Fi']},
            {'title': 'Parasite', 'description': 'A poor family schemes to infiltrate a wealthy household', 'type': 'movie', 'release_year': 2019, 'genres': ['Drama', 'Thriller']}
        ]
        
        added_count = 0
        for item in sample_media:
            existing = Media.query.filter_by(title=item['title']).first()
            if not existing:
                media = Media(
                    title=item['title'],
                    description=item['description'],
                    type=item['type'],
                    release_year=item['release_year']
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

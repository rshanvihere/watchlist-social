from flask import Blueprint, request, jsonify
from models import db, User, Watchlist
from datetime import datetime

users_bp = Blueprint('users', __name__)

@users_bp.route('/<int:user_id>', methods=['GET'])
def get_user_profile(user_id):
    try:
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        watched_count = Watchlist.query.filter_by(user_id=user_id, status='watched').count()
        wishlist_count = Watchlist.query.filter_by(user_id=user_id, status='wishlist').count()
        
        watched_items = Watchlist.query.filter_by(user_id=user_id, status='watched').all()
        ratings = [w.rating for w in watched_items if w.rating is not None]
        avg_rating = sum(ratings) / len(ratings) if ratings else 0
        
        user_data = user.to_dict()
        user_data['watched_count'] = watched_count
        user_data['wishlist_count'] = wishlist_count
        user_data['average_rating'] = round(avg_rating, 1)
        
        return jsonify(user_data), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@users_bp.route('/<int:user_id>', methods=['PUT'])
def update_user_profile(user_id):
    try:
        data = request.get_json()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        if 'full_name' in data:
            user.full_name = data['full_name']
        
        if 'bio' in data:
            user.bio = data['bio']
        
        if 'profile_picture' in data:
            user.profile_picture = data['profile_picture']
        
        if 'country' in data:
            user.country = data['country']
        
        user.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'message': 'Profile updated',
            'user': user.to_dict()
        }), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@users_bp.route('/search', methods=['GET'])
def search_users():
    try:
        query = request.args.get('q', '')
        
        if not query or len(query) < 2:
            return jsonify({'error': 'Query too short (minimum 2 characters)'}), 400
        
        users = User.query.filter(User.username.ilike(f'%{query}%')).limit(10).all()
        
        return jsonify([u.to_dict() for u in users]), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

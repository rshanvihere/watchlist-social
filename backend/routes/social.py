from flask import Blueprint, request, jsonify
from models import db, Connection, User, Watchlist
from sqlalchemy import or_

social_bp = Blueprint('social', __name__)

@social_bp.route('/connect', methods=['POST'])
def connect_user():
    try:
        data = request.get_json()
        user_id_1 = data.get('user_id_1')
        user_id_2 = data.get('user_id_2')
        
        if not user_id_1 or not user_id_2:
            return jsonify({'error': 'Missing user IDs'}), 400
        
        if user_id_1 == user_id_2:
            return jsonify({'error': 'Cannot connect with yourself'}), 400
        
        user1 = User.query.get(user_id_1)
        user2 = User.query.get(user_id_2)
        
        if not user1 or not user2:
            return jsonify({'error': 'One or both users not found'}), 404
        
        if user_id_1 > user_id_2:
            user_id_1, user_id_2 = user_id_2, user_id_1
        
        existing = Connection.query.filter_by(user_id_1=user_id_1, user_id_2=user_id_2).first()
        
        if existing:
            if existing.status == 'connected':
                return jsonify({'error': 'Already connected'}), 400
            else:
                existing.status = 'connected'
        else:
            connection = Connection(
                user_id_1=user_id_1,
                user_id_2=user_id_2,
                status='connected'
            )
            db.session.add(connection)
        
        db.session.commit()
        
        return jsonify({'message': 'Connected successfully'}), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@social_bp.route('/connections/<int:user_id>', methods=['GET'])
def get_connections(user_id):
    try:
        user = User.query.get(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        connections = Connection.query.filter(
            or_(
                Connection.user_id_1 == user_id,
                Connection.user_id_2 == user_id
            ),
            Connection.status == 'connected'
        ).all()
        
        connected_user_ids = []
        for conn in connections:
            other_id = conn.user_id_2 if conn.user_id_1 == user_id else conn.user_id_1
            connected_user_ids.append(other_id)
        
        connected_users = User.query.filter(User.id.in_(connected_user_ids)).all() if connected_user_ids else []
        
        return jsonify([u.to_dict() for u in connected_users]), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@social_bp.route('/similar-interests/<int:user_id>', methods=['GET'])
def find_similar_users(user_id):
    try:
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        user_watched = Watchlist.query.filter_by(user_id=user_id, status='watched').all()
        user_media_ids = [w.media_id for w in user_watched]
        
        if not user_media_ids:
            return jsonify([]), 200
        
        similar_users = db.session.query(User).join(
            Watchlist, Watchlist.user_id == User.id
        ).filter(
            Watchlist.media_id.in_(user_media_ids),
            User.id != user_id
        ).distinct().limit(10).all()
        
        return jsonify([u.to_dict() for u in similar_users]), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

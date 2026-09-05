from flask import Blueprint, request, jsonify
from models import db, Recommendation, Watchlist, Media, User
from utils.ai_recommendations import generate_recommendations

recommendations_bp = Blueprint('recommendations', __name__)

@recommendations_bp.route('/user/<int:user_id>', methods=['GET'])
def get_user_recommendations(user_id):
    try:
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        recommendations = Recommendation.query.filter_by(user_id=user_id).order_by(Recommendation.score.desc()).all()
        
        return jsonify([r.to_dict() for r in recommendations]), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@recommendations_bp.route('/generate', methods=['POST'])
def generate_ai_recommendations():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        
        if not user_id:
            return jsonify({'error': 'Missing user_id'}), 400
        
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        watched = Watchlist.query.filter_by(user_id=user_id, status='watched').all()
        wishlist = Watchlist.query.filter_by(user_id=user_id, status='wishlist').all()
        
        if not watched and not wishlist:
            return jsonify({
                'message': 'Add some movies to your watchlist first to get recommendations',
                'recommendations': []
            }), 200
        
        recommendations_list = generate_recommendations(user_id, watched, wishlist)
        
        Recommendation.query.filter_by(user_id=user_id).delete()
        
        for rec in recommendations_list:
            recommendation = Recommendation(
                user_id=user_id,
                media_id=rec['media_id'],
                score=rec['score'],
                reason=rec['reason']
            )
            db.session.add(recommendation)
        
        db.session.commit()
        
        return jsonify({
            'message': 'Recommendations generated successfully',
            'count': len(recommendations_list),
            'recommendations': [r.to_dict() for r in Recommendation.query.filter_by(user_id=user_id).order_by(Recommendation.score.desc()).all()]
        }), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

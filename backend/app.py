from flask import Flask
from flask_cors import CORS
from config import Config
from models import db, Genre
import os

app = Flask(__name__)
app.config.from_object(Config)

# Initialize Database
db.init_app(app)

# Initialize CORS
CORS(app, resources={r"/api/*": {"origins": "*"}})

# Register Blueprints
from routes.auth import auth_bp
from routes.movies import movies_bp
from routes.users import users_bp
from routes.recommendations import recommendations_bp
from routes.social import social_bp

app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(movies_bp, url_prefix='/api/movies')
app.register_blueprint(users_bp, url_prefix='/api/users')
app.register_blueprint(recommendations_bp, url_prefix='/api/recommendations')
app.register_blueprint(social_bp, url_prefix='/api/social')

# Health Check Route
@app.route('/api/health', methods=['GET'])
def health():
    return {'status': 'ok', 'message': 'Server is running'}, 200

# Create Tables
with app.app_context():
    db.create_all()
    # Seed the 12 genres once, if the table is empty
    if not Genre.query.first():
        seed = [
            ('Action', 'High-energy films with combat and adventure'),
            ('Romance', 'Love stories and emotional connections'),
            ('Supernatural', 'Magic, ghosts, and paranormal elements'),
            ('Comedy', 'Humor and funny moments'),
            ('Drama', 'Emotional and serious storylines'),
            ('Thriller', 'Suspenseful and intense plots'),
            ('Sci-Fi', 'Science fiction and futuristic concepts'),
            ('Horror', 'Scary and frightening content'),
            ('Fantasy', 'Magical worlds and mythical creatures'),
            ('Documentary', 'Real-life stories and educational content'),
            ('Adventure', 'Exciting journeys and explorations'),
            ('Crime', 'Detective and crime-solving stories'),
        ]
        for name, desc in seed:
            db.session.add(Genre(name=name, description=desc))
        db.session.commit()
        print("Seeded 12 genres!")
    print("Database initialized!")

if __name__ == '__main__':
    app.run(debug=True, host='localhost', port=5000)

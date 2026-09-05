import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Flask Config
    SECRET_KEY = os.getenv('SECRET_KEY', 'watchlist-secret-key-change-in-production')
    DEBUG = os.getenv('DEBUG', True)
    
    # Database Config
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'sqlite:///watchlist.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # API Config
    JSON_SORT_KEYS = False
    JSONIFY_PRETTYPRINT_REGULAR = True
    
    # CORS Config
    CORS_ORIGINS = ['http://localhost:3000', 'http://localhost:5500', 'http://localhost:8000', '*']

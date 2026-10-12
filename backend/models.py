from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# User Model
class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(120))
    bio = db.Column(db.Text)
    profile_picture = db.Column(db.String(255))
    country = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    watchlist = db.relationship('Watchlist', backref='user', lazy=True, cascade='all, delete-orphan')
    recommendations = db.relationship('Recommendation', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'full_name': self.full_name,
            'bio': self.bio,
            'profile_picture': self.profile_picture,
            'country': self.country,
            'created_at': self.created_at.isoformat()
        }

# Genre Model
class Genre(db.Model):
    __tablename__ = 'genres'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.Text)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description
        }

# Media Model (Movies/Series)
class Media(db.Model):
    __tablename__ = 'media'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    type = db.Column(db.String(20), nullable=False)
    release_year = db.Column(db.Integer)
    poster_url = db.Column(db.String(255))
    external_id = db.Column(db.String(255))
    runtime_minutes = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    genres = db.relationship('Genre', secondary='media_genres', lazy='subquery')
    watchlist_entries = db.relationship('Watchlist', backref='media', lazy=True, cascade='all, delete-orphan')
    recommendations = db.relationship('Recommendation', backref='media', lazy=True, cascade='all, delete-orphan')
    ratings = db.relationship('MediaRating', backref='media', lazy=True, cascade='all, delete-orphan', uselist=False)
    box_office = db.relationship('BoxOffice', backref='media', lazy=True, cascade='all, delete-orphan', uselist=False)
    country_box_offices = db.relationship('CountryBoxOffice', backref='media', lazy=True, cascade='all, delete-orphan')
    awards = db.relationship('MediaAward', backref='media', lazy=True, cascade='all, delete-orphan', uselist=False)
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'type': self.type,
            'release_year': self.release_year,
            'poster_url': self.poster_url,
            'runtime_minutes': self.runtime_minutes,
            'genres': [g.to_dict() for g in self.genres],
            'ratings': self.ratings.to_dict() if self.ratings else None,
            'box_office': self.box_office.to_dict() if self.box_office else None,
            'awards': self.awards.to_dict() if self.awards else None
        }

# Media Ratings Model
class MediaRating(db.Model):
    __tablename__ = 'media_ratings'
    
    id = db.Column(db.Integer, primary_key=True)
    media_id = db.Column(db.Integer, db.ForeignKey('media.id'), nullable=False, unique=True)
    imdb_rating = db.Column(db.Float)
    imdb_votes = db.Column(db.Integer)
    rotten_tomatoes_critics = db.Column(db.Float)  # 0-100
    rotten_tomatoes_audience = db.Column(db.Float)  # 0-100
    critics_consensus = db.Column(db.Text)
    audience_summary = db.Column(db.Text)
    ai_critics_summary = db.Column(db.Text)
    ai_audience_summary = db.Column(db.Text)
    last_updated = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'media_id': self.media_id,
            'imdb_rating': self.imdb_rating,
            'imdb_votes': self.imdb_votes,
            'rotten_tomatoes_critics': self.rotten_tomatoes_critics,
            'rotten_tomatoes_audience': self.rotten_tomatoes_audience,
            'critics_consensus': self.critics_consensus,
            'audience_summary': self.audience_summary,
            'ai_critics_summary': self.ai_critics_summary,
            'ai_audience_summary': self.ai_audience_summary
        }

# Media Awards Model
class MediaAward(db.Model):
    __tablename__ = 'media_awards'

    id = db.Column(db.Integer, primary_key=True)
    media_id = db.Column(db.Integer, db.ForeignKey('media.id'), nullable=False, unique=True)
    raw_text = db.Column(db.Text)
    parsed_summary = db.Column(db.Text)  # JSON string
    notable_awards = db.Column(db.Text)
    last_updated = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'media_id': self.media_id,
            'raw_text': self.raw_text,
            'parsed_summary': self.parsed_summary,
            'notable_awards': self.notable_awards,
            'last_updated': self.last_updated.isoformat() if self.last_updated else None
        }

# Box Office Model
class BoxOffice(db.Model):
    __tablename__ = 'box_office'
    
    id = db.Column(db.Integer, primary_key=True)
    media_id = db.Column(db.Integer, db.ForeignKey('media.id'), nullable=False, unique=True)
    worldwide_gross = db.Column(db.BigInteger)  # in USD
    domestic_gross = db.Column(db.BigInteger)   # USA/Canada in USD
    international_gross = db.Column(db.BigInteger)  # Rest of world in USD
    production_budget = db.Column(db.BigInteger)    # in USD
    net_profit = db.Column(db.BigInteger)           # Gross - Budget
    release_date = db.Column(db.Date)
    last_updated = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'media_id': self.media_id,
            'worldwide_gross': self.worldwide_gross,
            'domestic_gross': self.domestic_gross,
            'international_gross': self.international_gross,
            'production_budget': self.production_budget,
            'net_profit': self.net_profit,
            'release_date': self.release_date.isoformat() if self.release_date else None
        }

# Country-wise Box Office Model
class CountryBoxOffice(db.Model):
    __tablename__ = 'country_box_office'
    
    id = db.Column(db.Integer, primary_key=True)
    media_id = db.Column(db.Integer, db.ForeignKey('media.id'), nullable=False)
    country_code = db.Column(db.String(5), nullable=False)  # ISO 3166-1 alpha-2
    country_name = db.Column(db.String(100), nullable=False)
    gross_collection = db.Column(db.BigInteger)  # Gross in local currency or USD
    net_collection = db.Column(db.BigInteger)    # Net in local currency or USD
    release_date = db.Column(db.Date)
    
    __table_args__ = (
        db.UniqueConstraint('media_id', 'country_code', name='_media_country_uc'),
    )
    
    def to_dict(self):
        return {
            'id': self.id,
            'media_id': self.media_id,
            'country_code': self.country_code,
            'country_name': self.country_name,
            'gross_collection': self.gross_collection,
            'net_collection': self.net_collection,
            'release_date': self.release_date.isoformat() if self.release_date else None
        }

# Watchlist Model
class Watchlist(db.Model):
    __tablename__ = 'watchlist'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    media_id = db.Column(db.Integer, db.ForeignKey('media.id'), nullable=False)
    status = db.Column(db.String(20), nullable=False)
    rating = db.Column(db.Float)
    review = db.Column(db.Text)
    watched_date = db.Column(db.DateTime)
    added_date = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'media_id': self.media_id,
            'media': self.media.to_dict(),
            'status': self.status,
            'rating': self.rating,
            'review': self.review,
            'watched_date': self.watched_date.isoformat() if self.watched_date else None,
            'added_date': self.added_date.isoformat()
        }

# Connection Model (Friends/Followers)
class Connection(db.Model):
    __tablename__ = 'connections'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id_1 = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    user_id_2 = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    status = db.Column(db.String(20), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# Recommendation Model
class Recommendation(db.Model):
    __tablename__ = 'recommendations'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    media_id = db.Column(db.Integer, db.ForeignKey('media.id'), nullable=False)
    score = db.Column(db.Float, nullable=False)
    reason = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'media': self.media.to_dict(),
            'score': self.score,
            'reason': self.reason,
            'created_at': self.created_at.isoformat()
        }

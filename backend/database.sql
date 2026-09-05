-- Users Table
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username VARCHAR(80) UNIQUE NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(120),
    bio TEXT,
    profile_picture VARCHAR(255),
    country VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Genres Table
CREATE TABLE IF NOT EXISTS genres (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(50) UNIQUE NOT NULL,
    description TEXT
);

-- Movies/Series Table
CREATE TABLE IF NOT EXISTS media (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    type VARCHAR(20) NOT NULL,
    release_year INTEGER,
    poster_url VARCHAR(255),
    external_id VARCHAR(255),
    runtime_minutes INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Media Ratings Table (IMDB, Rotten Tomatoes, etc.)
CREATE TABLE IF NOT EXISTS media_ratings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    media_id INTEGER NOT NULL,
    imdb_rating FLOAT,
    imdb_votes INTEGER,
    rotten_tomatoes_critics FLOAT,
    rotten_tomatoes_audience FLOAT,
    critics_consensus TEXT,
    audience_summary TEXT,
    ai_critics_summary TEXT,
    ai_audience_summary TEXT,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (media_id) REFERENCES media(id) ON DELETE CASCADE,
    UNIQUE(media_id)
);

-- Box Office Data Table
CREATE TABLE IF NOT EXISTS box_office (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    media_id INTEGER NOT NULL,
    worldwide_gross BIGINT,
    domestic_gross BIGINT,
    international_gross BIGINT,
    production_budget BIGINT,
    net_profit BIGINT,
    release_date DATE,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (media_id) REFERENCES media(id) ON DELETE CASCADE,
    UNIQUE(media_id)
);

-- Country-wise Box Office Table
CREATE TABLE IF NOT EXISTS country_box_office (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    media_id INTEGER NOT NULL,
    country_code VARCHAR(5) NOT NULL,
    country_name VARCHAR(100) NOT NULL,
    gross_collection BIGINT,
    net_collection BIGINT,
    release_date DATE,
    FOREIGN KEY (media_id) REFERENCES media(id) ON DELETE CASCADE,
    UNIQUE(media_id, country_code)
);

-- Media Genres (Many-to-Many)
CREATE TABLE IF NOT EXISTS media_genres (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    media_id INTEGER NOT NULL,
    genre_id INTEGER NOT NULL,
    FOREIGN KEY (media_id) REFERENCES media(id) ON DELETE CASCADE,
    FOREIGN KEY (genre_id) REFERENCES genres(id) ON DELETE CASCADE,
    UNIQUE(media_id, genre_id)
);

-- Watchlist Table
CREATE TABLE IF NOT EXISTS watchlist (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    media_id INTEGER NOT NULL,
    status VARCHAR(20) NOT NULL,
    rating FLOAT,
    review TEXT,
    watched_date TIMESTAMP,
    added_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (media_id) REFERENCES media(id) ON DELETE CASCADE,
    UNIQUE(user_id, media_id)
);

-- Connections/Friendships Table
CREATE TABLE IF NOT EXISTS connections (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id_1 INTEGER NOT NULL,
    user_id_2 INTEGER NOT NULL,
    status VARCHAR(20) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id_1) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id_2) REFERENCES users(id) ON DELETE CASCADE,
    CHECK (user_id_1 < user_id_2)
);

-- User Recommendations Table
CREATE TABLE IF NOT EXISTS recommendations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    media_id INTEGER NOT NULL,
    score FLOAT NOT NULL,
    reason VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (media_id) REFERENCES media(id) ON DELETE CASCADE
);

-- Insert Sample Genres
INSERT OR IGNORE INTO genres (name, description) VALUES 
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
('Crime', 'Detective and crime-solving stories');

# Watchlist Social - Movie & Series Community Platform

🎬 A social platform for managing your movie and series watchlist with AI-powered recommendations and community connections.

## ✨ Features

### 📺 Watchlist Management
- Track movies and series you've already watched
- Create a wishlist of movies you want to watch
- Organize content by genres (Romance, Action, Supernatural, Comedy, Drama, Thriller, Sci-Fi, Horror, Fantasy, Documentary, Adventure, Crime)
- Rate movies/series on a scale of 0-10
- Write personal reviews for content you've watched

### 🤖 AI-Powered Recommendations
- Intelligent recommendation engine that analyzes your watched content and preferences
- Suggests movies and series based on genres you enjoy
- Considers both watched history and wishlist when generating recommendations
- Scores recommendations for relevance

### 👥 Social Features
- Find users with similar movie tastes
- Connect with other movie/series enthusiasts
- View other users' profiles and their watchlist statistics
- Build a community of like-minded viewers

### 📊 Personal Statistics
- Track total movies watched
- See wishlist count
- View your average rating across all watched content
- Monitor your viewing habits and preferences

## 🛠 Tech Stack

**Backend:**
- Python (Flask framework)
- SQLAlchemy ORM
- SQLite Database

**Frontend:**
- HTML5
- CSS3 (with gradient backgrounds and responsive design)
- Vanilla JavaScript (no frameworks)

**AI/ML:**
- Scikit-learn for recommendation algorithms
- TF-IDF and cosine similarity for genre matching

## 📁 Project Structure

```
watchlist-social/
├── backend/
│   ├── app.py                 # Main Flask application
│   ├── config.py              # Configuration settings
│   ├── models.py              # Database models (User, Media, Watchlist, etc.)
│   ├── requirements.txt        # Python dependencies
│   ├── database.sql           # Database schema with sample data
│   ├── routes/
│   │   ├── auth.py           # Login & Registration endpoints
│   │   ├── movies.py         # Movie/Series management endpoints
│   │   ├── users.py          # User profile endpoints
│   │   ├── recommendations.py # AI recommendations endpoints
│   │   └── social.py         # Social/Connection endpoints
│   └── utils/
│       ├── ai_recommendations.py  # Recommendation algorithm
│       └── validators.py          # Input validation
│
├── frontend/
│   ├── index.html             # Login & Registration page
│   ├── css/
│   │   └── style.css          # Main stylesheet
│   ├── js/
│   │   ├── api.js             # API client functions
│   │   ├── auth.js            # Authentication logic
│   │   ├── main.js            # Main app initialization
│   │   ├── watchlist.js       # Watchlist management
│   │   └── recommendations.js # Recommendations display
│   └── pages/
│       ├── dashboard.html     # Home dashboard
│       ├── watchlist.html     # Watchlist page
│       ├── recommendations.html # Recommendations page
│       ├── profile.html       # User profile page
│       └── community.html     # Community & connections page
│
├── .gitignore
├── .env.example
└── README.md
```

## 🚀 Quick Start Guide

### Prerequisites
- Python 3.8 or higher
- Any modern web browser (Chrome, Firefox, Safari, Edge)
- Git (for cloning the repository)

### Backend Setup

1. **Navigate to backend folder:**
   ```bash
   cd backend
   ```

2. **Create a Python virtual environment:**
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment:**
   - **Windows:**
     ```bash
     venv\Scripts\activate
     ```
   - **macOS/Linux:**
     ```bash
     source venv/bin/activate
     ```

4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Run the Flask server:**
   ```bash
   python app.py
   ```
   The server will start on `http://localhost:5000`

### Frontend Setup

**Option 1: Using Python's HTTP Server (Recommended)**
1. **Open a new terminal and navigate to frontend folder:**
   ```bash
   cd frontend
   ```

2. **Start a simple HTTP server:**
   ```bash
   python -m http.server 8000
   ```
   The frontend will be available at `http://localhost:8000`

**Option 2: Open directly in browser**
1. Navigate to `frontend/index.html` and open it in your web browser
2. Note: Some features may not work due to CORS restrictions

## 📖 How to Use

### 1. Register/Login
- Go to `http://localhost:8000` (or open `frontend/index.html`)
- Create a new account or login with existing credentials
- Username must be 3-20 characters (alphanumeric and underscore only)

### 2. Browse & Add Movies
- On the Dashboard, view all available movies and series
- Click "Watched" to mark as already watched
- Click "Wishlist" to add to your watchlist
- Use sample data by clicking the "Add Sample Data" button if database is empty

### 3. Manage Your Watchlist
- Visit "My Watchlist" page
- View your watched movies and wishlist separately
- Rate and write reviews for watched content
- Remove items from your watchlist

### 4. Get Recommendations
- Go to "Recommendations" page
- Click "Generate Recommendations"
- AI analyzes your preferences and suggests movies you might like
- Add recommended movies directly to your wishlist

### 5. Update Your Profile
- Go to "Profile" page
- View your statistics (movies watched, wishlist count, average rating)
- Edit your full name and bio
- Save changes

### 6. Find Community
- Visit "Community" page
- See users with similar movie tastes
- Search for other users by username
- Connect with users to build your network
- View your connections

## 🧠 How the AI Recommendation System Works

The recommendation algorithm is based on genre matching:

1. **Analyzes watched movies** - Extracts all genres from movies you've watched
2. **Analyzes wishlist** - Extracts genres from your wishlist (weighted lower)
3. **Scores available media** - For each movie not in your watchlist:
   - Matching watched genres: +2.0 points per genre
   - Matching wishlist genres: +1.5 points per genre
   - Media type similarity: +0.5 points (if no other matches)
4. **Ranks recommendations** - Sorts by score and returns top 10
5. **Provides reasoning** - Explains why each movie is recommended

**Example:**
- You watched 3 Action movies and 2 Romance movies
- You wishlisted 1 Sci-Fi movie
- A new Action/Sci-Fi movie scores: 3×2.0 + 1×1.5 = 7.5 points
- Recommendation: "Matches: Action (3 watched), Sci-Fi (in wishlist)"

## 🔌 API Endpoints

### Authentication
```
POST   /api/auth/register      Register new user
POST   /api/auth/login         Login user
```

### Movies/Series
```
GET    /api/movies/            Get all movies/series (filters: type, genre_id, title)
GET    /api/movies/<id>        Get specific movie/series
POST   /api/movies/watchlist/add           Add to watchlist
GET    /api/movies/watchlist/<user_id>    Get user's watchlist
PUT    /api/movies/watchlist/<id>/rate    Rate and review
DELETE /api/movies/watchlist/<id>         Remove from watchlist
GET    /api/movies/genres      Get all genres
POST   /api/movies/add-sample  Add sample media data
```

### Users
```
GET    /api/users/<id>         Get user profile
PUT    /api/users/<id>         Update user profile
GET    /api/users/search       Search users by username
```

### Recommendations
```
GET    /api/recommendations/user/<id>     Get user's recommendations
POST   /api/recommendations/generate      Generate new recommendations
```

### Social
```
POST   /api/social/connect                    Connect with another user
GET    /api/social/connections/<user_id>     Get user's connections
GET    /api/social/similar-interests/<id>    Find users with similar taste
```

## 📊 Database Schema

### Users Table
Stores user account information and profile details
- id, username, email, password_hash, full_name, bio, profile_picture, created_at, updated_at

### Media Table
Stores movies and series information
- id, title, description, type (movie/series), release_year, poster_url, external_id, created_at

### Genres Table
Stores available genres
- id, name, description
- Pre-populated: Action, Romance, Supernatural, Comedy, Drama, Thriller, Sci-Fi, Horror, Fantasy, Documentary, Adventure, Crime

### Watchlist Table
Tracks user's watched and wishlist items
- id, user_id, media_id, status (watched/wishlist), rating, review, watched_date, added_date, updated_at

### Connections Table
Tracks friendships between users
- id, user_id_1, user_id_2, status (connected/pending/blocked), created_at

### Recommendations Table
Stores AI-generated recommendations
- id, user_id, media_id, score, reason, created_at

## 🎯 Sample Genres

The database comes pre-populated with these genres:
- 🔥 Action - High-energy films with combat and adventure
- 💕 Romance - Love stories and emotional connections
- 👻 Supernatural - Magic, ghosts, and paranormal elements
- 😄 Comedy - Humor and funny moments
- 🎭 Drama - Emotional and serious storylines
- 😰 Thriller - Suspenseful and intense plots
- 🚀 Sci-Fi - Science fiction and futuristic concepts
- 🎪 Horror - Scary and frightening content
- ✨ Fantasy - Magical worlds and mythical creatures
- 📚 Documentary - Real-life stories and educational content
- 🧗 Adventure - Exciting journeys and explorations
- 🔍 Crime - Detective and crime-solving stories

## 🔐 Security Notes

- Passwords are hashed using Werkzeug security
- Email validation is performed on registration
- Username validation (alphanumeric and underscore only)
- CORS is enabled for development (should be restricted in production)
- No JWT tokens implemented yet (future enhancement)

## 🐛 Troubleshooting

### Backend won't start
- Ensure Python 3.8+ is installed
- Check virtual environment is activated
- Run `pip install -r requirements.txt` again
- Check if port 5000 is available

### Frontend can't connect to backend
- Ensure backend is running on `http://localhost:5000`
- Check CORS configuration in `backend/config.py`
- Check browser console for errors (F12 → Console)

### Database issues
- Delete `backend/watchlist.db` to reset database
- Re-run backend to recreate schema
- Use "Add Sample Data" button to populate test data

### Recommendations not appearing
- Add movies to your watchlist first
- Click "Generate Recommendations" button
- Wait a few seconds for AI to process

## 📝 Sample Data

Click the "Add Sample Data" button on the dashboard to populate the database with:
- Breaking Bad (Series)
- The Witcher (Series)
- Inception (Movie)
- The Notebook (Movie)
- Stranger Things (Series)
- Parasite (Movie)

## 🚀 Future Enhancements

- [ ] JWT token authentication for better security
- [ ] Movie posters and images
- [ ] Real-time notifications
- [ ] Advanced search and filtering
- [ ] User ratings and reviews visibility
- [ ] Trending movies/series
- [ ] Email notifications
- [ ] Mobile app version
- [ ] Integration with TMDB/IMDb API
- [ ] Watch party scheduling
- [ ] Comments and discussions
- [ ] Advanced recommendation algorithms (collaborative filtering)

## 📚 Learning Resources

This project covers:
- **Backend:** Flask, SQLAlchemy ORM, REST APIs, Database design
- **Frontend:** HTML5, CSS3, Vanilla JavaScript, API integration
- **Database:** SQL, relationships, constraints, query optimization
- **AI/ML:** Genre-based recommendations, scoring algorithms
- **Full-Stack:** Complete development workflow

## 🤝 Contributing

Feel free to fork and submit pull requests with improvements!

## 📄 License

This project is open source and available under the MIT License.

## 👨‍💻 Author

Created as a learning project to understand full-stack web development with Python, HTML, CSS, and JavaScript.

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Review the README.md and API documentation
3. Check browser console for error messages
4. Verify backend and frontend are running correctly

---

**Happy watching! 🍿🎬**

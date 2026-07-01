import os
import requests
from flask import Flask, current_app, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from database import close_db, get_db, init_db
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "adix-m-hub-secret-2024")
app.teardown_appcontext(close_db)

OMDB_API_KEY = os.environ.get("OMDB_API_KEY", "").strip()
OMDB_BASE_URL = "https://www.omdbapi.com/"

HOME_SECTIONS = {
    "trending": ["batman", "spider", "avatar", "matrix", "mission"],
    "popular": ["marvel", "star", "harry", "lord", "jurassic"],
    "top_rated": ["godfather", "shawshank", "dark knight", "inception", "parasite"],
    "now_playing": ["dune", "oppenheimer", "barbie", "inside out", "deadpool"],
}

GENRES = [
    {"id": "action", "name": "Action"},
    {"id": "adventure", "name": "Adventure"},
    {"id": "animation", "name": "Animation"},
    {"id": "comedy", "name": "Comedy"},
    {"id": "crime", "name": "Crime"},
    {"id": "documentary", "name": "Documentary"},
    {"id": "drama", "name": "Drama"},
    {"id": "family", "name": "Family"},
    {"id": "fantasy", "name": "Fantasy"},
    {"id": "history", "name": "History"},
    {"id": "horror", "name": "Horror"},
    {"id": "music", "name": "Music"},
    {"id": "mystery", "name": "Mystery"},
    {"id": "romance", "name": "Romance"},
    {"id": "sci-fi", "name": "Sci-Fi"},
    {"id": "thriller", "name": "Thriller"},
    {"id": "war", "name": "War"},
    {"id": "western", "name": "Western"},
]

# ── helpers ──────────────────────────────────────────────────────────────────

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated

def omdb_get(params=None):
    params = params or {}
    if not OMDB_API_KEY:
        current_app.logger.error("OMDb credentials are missing. Set OMDB_API_KEY in .env.")
        return {}
    params["apikey"] = OMDB_API_KEY
    try:
        r = requests.get(OMDB_BASE_URL, params=params, timeout=12)
        r.raise_for_status()
        data = r.json()
        if data.get("Response") == "False":
            current_app.logger.warning("OMDb request returned no data: %s", data.get("Error", "Unknown error"))
            return {}
        return data
    except requests.RequestException as exc:
        current_app.logger.error("OMDb request failed: %s", exc)
        return {}

def parse_rating(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0

def parse_runtime(value):
    if not value or value == "N/A":
        return None
    try:
        return int(value.split()[0])
    except (ValueError, IndexError):
        return None

def poster_url(value):
    if value and value != "N/A":
        return value
    return url_for("static", filename="images/no-poster.png")

def normalize_omdb_movie(data, detailed=False):
    title = data.get("Title") or data.get("title") or "Untitled"
    imdb_id = data.get("imdbID") or data.get("id")
    year = data.get("Year", "")
    poster = poster_url(data.get("Poster"))
    movie = {
        "id": imdb_id,
        "imdb_id": imdb_id,
        "title": title,
        "overview": data.get("Plot") if data.get("Plot") != "N/A" else "",
        "release_date": data.get("Released") if detailed and data.get("Released") != "N/A" else year[:4],
        "vote_average": parse_rating(data.get("imdbRating")),
        "vote_count": data.get("imdbVotes", "0").replace(",", "") if detailed else 0,
        "poster_url": poster,
        "backdrop_url": poster,
        "runtime": parse_runtime(data.get("Runtime")),
        "tagline": "",
        "genres": [],
    }
    if detailed and data.get("Genre") and data["Genre"] != "N/A":
        movie["genres"] = [
            {"id": genre.strip().lower().replace(" ", "-"), "name": genre.strip()}
            for genre in data["Genre"].split(",")
        ]
    return movie

def omdb_search(query, page=1, limit=8):
    data = omdb_get({"s": query, "type": "movie", "page": page})
    raw_movies = data.get("Search", [])[:limit]
    return [normalize_omdb_movie(movie) for movie in raw_movies], int(data.get("totalResults", 0) or 0)

def omdb_movie(imdb_id):
    data = omdb_get({"i": imdb_id, "plot": "full"})
    if not data:
        return {}
    return normalize_omdb_movie(data, detailed=True)

def movie_results(section, limit):
    movies = []
    seen = set()
    for query in HOME_SECTIONS[section]:
        results, _ = omdb_search(query, limit=4)
        for movie in results:
            if movie["id"] and movie["id"] not in seen:
                # OMDb search results do not include imdbRating, so hydrate it per movie.
                detail = omdb_get({"i": movie["id"]})
                if detail:
                    movie["vote_average"] = parse_rating(detail.get("imdbRating"))
                movies.append(movie)
                seen.add(movie["id"])
            if len(movies) >= limit:
                return movies
    return movies

# ── auth ──────────────────────────────────────────────────────────────────────

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email    = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        confirm  = request.form.get("confirm", "")
        if not username or not email or not password:
            flash("All fields are required.", "danger")
            return render_template("register.html")
        if password != confirm:
            flash("Passwords do not match.", "danger")
            return render_template("register.html")
        db = get_db()
        existing = db.execute("SELECT id FROM users WHERE username=? OR email=?",
                              (username, email)).fetchone()
        if existing:
            flash("Username or email already taken.", "danger")
            return render_template("register.html")
        db.execute(
            "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
            (username, email, generate_password_hash(password))
        )
        db.commit()
        flash("Account created! Please log in.", "success")
        return redirect(url_for("login"))
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        db = get_db()
        user = db.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
        if not user or not check_password_hash(user["password_hash"], password):
            flash("Invalid username or password.", "danger")
            return render_template("login.html")
        session["user_id"]  = user["id"]
        session["username"] = user["username"]
        flash(f"Welcome back, {user['username']}!", "success")
        return redirect(url_for("index"))
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("index"))

# ── pages ─────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    trending = movie_results("trending", 10)
    popular = movie_results("popular", 8)
    top_rated = movie_results("top_rated", 8)
    now_playing = movie_results("now_playing", 8)

    return render_template("index.html",
                           trending=trending,
                           popular=popular,
                           top_rated=top_rated,
                           now_playing=now_playing)

@app.route("/movie/<movie_id>")
def movie_detail(movie_id):
    movie = omdb_movie(movie_id)
    if not movie:
        flash("Movie not found.", "danger")
        return redirect(url_for("index"))

    trailer = None
    cast = []

    similar_query = movie["genres"][0]["name"] if movie.get("genres") else movie["title"]
    similar = [m for m in omdb_search(similar_query, limit=6)[0] if m["id"] != movie_id]

    # user-specific data
    is_favorite   = False
    is_watchlist  = False
    user_review   = None
    user_rating   = None
    reviews       = []

    if "user_id" in session:
        db = get_db()
        is_favorite  = bool(db.execute(
            "SELECT 1 FROM favorites WHERE user_id=? AND movie_id=?",
            (session["user_id"], movie_id)).fetchone())
        is_watchlist = bool(db.execute(
            "SELECT 1 FROM watchlist WHERE user_id=? AND movie_id=?",
            (session["user_id"], movie_id)).fetchone())
        row = db.execute(
            "SELECT * FROM reviews WHERE user_id=? AND movie_id=?",
            (session["user_id"], movie_id)).fetchone()
        if row:
            user_review = row["content"]
            user_rating = row["rating"]

    # all reviews for this movie
    db = get_db()
    reviews = db.execute("""
        SELECT r.*, u.username
        FROM reviews r JOIN users u ON r.user_id = u.id
        WHERE r.movie_id = ?
        ORDER BY r.created_at DESC
    """, (movie_id,)).fetchall()

    return render_template("movie_detail.html",
                           movie=movie,
                           trailer=trailer,
                           cast=cast,
                           similar=similar,
                           is_favorite=is_favorite,
                           is_watchlist=is_watchlist,
                           user_review=user_review,
                           user_rating=user_rating,
                           reviews=reviews)

@app.route("/search")
def search():
    query = request.args.get("q", "").strip()
    page  = int(request.args.get("page", 1))
    results = []
    total_pages = 1
    total_results = 0
    if query:
        results, total_results = omdb_search(query, page=page, limit=10)
        total_pages = min(max((total_results + 9) // 10, 1), 100)
    return render_template("search.html",
                           query=query,
                           results=results,
                           page=page,
                           total_pages=total_pages,
                           total_results=total_results)

@app.route("/recommendations")
@login_required
def recommendations():
    db = get_db()
    # Get genres from user's favorites
    fav_ids = [r["movie_id"] for r in db.execute(
        "SELECT movie_id FROM favorites WHERE user_id=?",
        (session["user_id"],)).fetchall()]

    genre_counts = {}
    for mid in fav_ids[:10]:
        data = omdb_movie(str(mid))
        for g in data.get("genres", []):
            genre_counts[g["name"]] = genre_counts.get(g["name"], 0) + 1

    if genre_counts:
        top_genre = max(genre_counts, key=genre_counts.get)
        movies = [m for m in omdb_search(top_genre, limit=12)[0] if m["id"] not in fav_ids]
    else:
        movies = movie_results("trending", 12)

    return render_template("recommendations.html", movies=movies)

@app.route("/favorites")
@login_required
def favorites():
    db = get_db()
    rows = db.execute(
        "SELECT * FROM favorites WHERE user_id=? ORDER BY added_at DESC",
        (session["user_id"],)).fetchall()
    movies = []
    for row in rows:
        data = omdb_movie(str(row["movie_id"]))
        if data:
            movies.append(data)
    return render_template("favorites.html", movies=movies)

@app.route("/watchlist")
@login_required
def watchlist():
    db = get_db()
    rows = db.execute(
        "SELECT * FROM watchlist WHERE user_id=? ORDER BY added_at DESC",
        (session["user_id"],)).fetchall()
    movies = []
    for row in rows:
        data = omdb_movie(str(row["movie_id"]))
        if data:
            movies.append(data)
    return render_template("watchlist.html", movies=movies)

# ── AJAX actions ──────────────────────────────────────────────────────────────

@app.route("/toggle_favorite/<movie_id>", methods=["POST"])
@login_required
def toggle_favorite(movie_id):
    db = get_db()
    existing = db.execute(
        "SELECT 1 FROM favorites WHERE user_id=? AND movie_id=?",
        (session["user_id"], movie_id)).fetchone()
    if existing:
        db.execute("DELETE FROM favorites WHERE user_id=? AND movie_id=?",
                   (session["user_id"], movie_id))
        status = "removed"
    else:
        db.execute("INSERT INTO favorites (user_id, movie_id) VALUES (?, ?)",
                   (session["user_id"], movie_id))
        status = "added"
    db.commit()
    return jsonify({"status": status})

@app.route("/toggle_watchlist/<movie_id>", methods=["POST"])
@login_required
def toggle_watchlist(movie_id):
    db = get_db()
    existing = db.execute(
        "SELECT 1 FROM watchlist WHERE user_id=? AND movie_id=?",
        (session["user_id"], movie_id)).fetchone()
    if existing:
        db.execute("DELETE FROM watchlist WHERE user_id=? AND movie_id=?",
                   (session["user_id"], movie_id))
        status = "removed"
    else:
        db.execute("INSERT INTO watchlist (user_id, movie_id) VALUES (?, ?)",
                   (session["user_id"], movie_id))
        status = "added"
    db.commit()
    return jsonify({"status": status})

@app.route("/review/<movie_id>", methods=["POST"])
@login_required
def submit_review(movie_id):
    content = request.form.get("content", "").strip()
    rating  = request.form.get("rating", "0")
    try:
        rating = int(rating)
        if not 1 <= rating <= 10:
            raise ValueError
    except ValueError:
        flash("Rating must be between 1 and 10.", "danger")
        return redirect(url_for("movie_detail", movie_id=movie_id))
    if not content:
        flash("Review cannot be empty.", "danger")
        return redirect(url_for("movie_detail", movie_id=movie_id))
    db = get_db()
    existing = db.execute(
        "SELECT id FROM reviews WHERE user_id=? AND movie_id=?",
        (session["user_id"], movie_id)).fetchone()
    if existing:
        db.execute(
            "UPDATE reviews SET content=?, rating=? WHERE id=?",
            (content, rating, existing["id"]))
    else:
        db.execute(
            "INSERT INTO reviews (user_id, movie_id, content, rating) VALUES (?, ?, ?, ?)",
            (session["user_id"], movie_id, content, rating))
    db.commit()
    flash("Review submitted!", "success")
    return redirect(url_for("movie_detail", movie_id=movie_id))

@app.route("/delete_review/<movie_id>", methods=["POST"])
@login_required
def delete_review(movie_id):
    db = get_db()
    db.execute("DELETE FROM reviews WHERE user_id=? AND movie_id=?",
               (session["user_id"], movie_id))
    db.commit()
    flash("Review deleted.", "info")
    return redirect(url_for("movie_detail", movie_id=movie_id))

# ── genres browse ─────────────────────────────────────────────────────────────

@app.route("/genre/<genre_id>")
def genre(genre_id):
    page = int(request.args.get("page", 1))
    genres = GENRES
    genre_name = next((g["name"] for g in genres if g["id"] == genre_id), genre_id.replace("-", " ").title())
    movies, total_results = omdb_search(genre_name, page=page, limit=10)
    total_pages = min(max((total_results + 9) // 10, 1), 100)
    return render_template("genre.html",
                           movies=movies,
                           genre_name=genre_name,
                           genre_id=genre_id,
                           genres=genres,
                           page=page,
                           total_pages=total_pages)

# ── profile ───────────────────────────────────────────────────────────────────

@app.route("/profile")
@login_required
def profile():
    db = get_db()
    fav_count = db.execute(
        "SELECT COUNT(*) FROM favorites WHERE user_id=?",
        (session["user_id"],)).fetchone()[0]
    wl_count = db.execute(
        "SELECT COUNT(*) FROM watchlist WHERE user_id=?",
        (session["user_id"],)).fetchone()[0]
    rev_count = db.execute(
        "SELECT COUNT(*) FROM reviews WHERE user_id=?",
        (session["user_id"],)).fetchone()[0]
    recent_reviews = db.execute("""
        SELECT r.*, u.username
        FROM reviews r JOIN users u ON r.user_id = u.id
        WHERE r.user_id = ?
        ORDER BY r.created_at DESC LIMIT 5
    """, (session["user_id"],)).fetchall()
    return render_template("profile.html",
                           fav_count=fav_count,
                           wl_count=wl_count,
                           rev_count=rev_count,
                           recent_reviews=recent_reviews)

# ── init & run ────────────────────────────────────────────────────────────────

with app.app_context():
    init_db()

if __name__ == "__main__":
    app.run(debug=True)

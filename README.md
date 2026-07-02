# Adix-M-HUB

#### Video Demo: https://youtu.be/cLiBNUyBJRg

#### Description:

## What is Adix-M-HUB?

Adix-M-HUB is a full-featured web-based movie platform built as the final project for CS50x. It lets users discover movies, search by title or genre, save favorites, build a personal watchlist, write reviews, rate films, and receive personalized recommendations — all powered by the TMDb (The Movie Database) API for live movie data and a local SQLite database for user data.

The name stands for **Adix Movie Hub**, combining a personal identity with the purpose of the platform: a hub for everything cinematic.

---

## Features

- **User Authentication** — Secure registration and login using hashed passwords (via Werkzeug's `generate_password_hash` and `check_password_hash`). Sessions are managed server-side via Flask's session system.
- **Movie Discovery** — The home page displays trending movies of the week, currently popular titles, now-playing releases, and top-rated films — all fetched live from the TMDb API.
- **Search** — A live search bar with debounced input allows users to search for any movie by title. Results are paginated and include year and rating.
- **Genre Browsing** — Users can browse all TMDb movie genres, with genre pages that list movies sorted by popularity and paginated navigation.
- **Movie Detail Pages** — Each movie has a dedicated page showing its poster, backdrop, tagline, overview, genres, runtime, vote count, cast (with profile photos), a YouTube trailer modal, similar movies, and user reviews.
- **Favorites** — Logged-in users can heart ❤ any movie to add it to their personal favorites list. This uses a JavaScript `fetch()` POST request for a smooth AJAX experience with no page reload.
- **Watchlist** — Separately from favorites, users can bookmark 📌 movies for later viewing. Same AJAX interaction pattern.
- **Reviews & Ratings** — Users can submit a written review and a numeric rating (1–10) for any movie. Reviews are stored in SQLite and displayed to all visitors on the movie page. Users can update or delete their own review.
- **Personalized Recommendations** — The recommendations page analyses the genres of a user's favorited movies, finds the most-loved genre, and surfaces high-popularity movies from that genre they haven't already favorited.
- **Dark / Light Mode** — A persistent theme toggle in the navbar switches between dark (default) and light palettes. The preference is stored in `localStorage` and applied instantly on every page without a flash.
- **Responsive Design** — The layout adapts to mobile, tablet, and desktop viewports with a collapsible hamburger menu on small screens.

---

## Files & Structure

```
adix-m-hub/
├── app.py                  # Flask application, all routes
├── database.py             # SQLite connection, schema, init
├── requirements.txt        # Python dependencies
├── .env.example            # Template for environment variables
├── create_placeholders.py  # Script to generate fallback images
├── instance/
│   └── adix.db             # SQLite database (auto-created)
├── static/
│   ├── css/
│   │   └── style.css       # All styles — dark/light mode, components
│   ├── js/
│   │   └── main.js         # Theme toggle, AJAX actions, modals
│   └── images/
│       ├── no-poster.png   # Fallback when TMDb has no poster
│       └── no-avatar.png   # Fallback for cast profile photos
└── templates/
    ├── layout.html          # Base template: navbar, flash toasts, footer
    ├── index.html           # Home page with hero slideshow
    ├── movie_detail.html    # Full movie page with cast, trailer, reviews
    ├── search.html          # Search results + genre browser
    ├── genre.html           # Movies filtered by genre
    ├── favorites.html       # User's favorited movies
    ├── watchlist.html       # User's watchlist
    ├── recommendations.html # Personalized picks
    ├── profile.html         # User profile stats and links
    ├── login.html           # Login form
    ├── register.html        # Registration form
    └── partials/
        └── movie_card.html  # Reusable movie card component
```

### `app.py`
The heart of the application. Uses Flask to define all URL routes. Each route either renders a Jinja2 template or returns JSON (for the AJAX toggle endpoints). The `tmdb_get()` helper centralizes all TMDb API calls, attaching the API key and language automatically. The `add_image_urls()` helper builds full CDN image URLs from TMDb's relative paths. Authentication is enforced with a `@login_required` decorator.

### `database.py`
Handles everything database-related: opening a per-request SQLite connection via Flask's `g` object, tearing it down at the end of the request, and running the `CREATE TABLE IF NOT EXISTS` schema on startup. The four tables are: `users`, `favorites`, `watchlist`, and `reviews`.

### `static/css/style.css`
Over 700 lines of hand-written CSS. Uses CSS custom properties (variables) extensively — the entire dark/light theme switch is achieved by swapping a single `data-theme` attribute on `<html>` and redefining the CSS variable values. Key design decisions: Playfair Display serif for headings (cinematic feel), Inter for body text (clean readability), amber/gold accent color (`#e8a020`) inspired by the warm glow of cinema projection. The `navbar` uses `backdrop-filter: blur()` for a frosted-glass effect on scroll.

### `static/js/main.js`
Handles client-side interactivity: the dark/light toggle with `localStorage` persistence, the mobile hamburger menu, AJAX POST requests for favorites and watchlist with instant visual feedback via toast notifications (no page reload needed), the YouTube trailer modal (opens/closes cleanly, stops playback on close), and auto-dismissing flash toast messages.

### `templates/layout.html`
The Jinja2 base template extended by every page. Includes the responsive navbar with search, the navigation links that show different options for logged-in vs. anonymous users, the flash message container, and the footer with TMDb attribution.

---

## Design Decisions

**Why Flask over FastAPI?** Flask was taught in CS50x Week 9 and is a natural fit for a traditional server-rendered web app with HTML templates. FastAPI is excellent for pure REST APIs, but Flask's Jinja2 integration and session handling made it the right choice here.

**Why SQLite?** CS50x Week 7 covers SQL with SQLite, making it the most natural choice. For a project at this scale, SQLite is more than sufficient. The database stores only user-generated data (accounts, favorites, watchlist, reviews) — all movie data comes from TMDb's API at request time.

**Why no SQLAlchemy ORM?** To stay close to the CS50 spirit of understanding the SQL queries you write. Raw `db.execute()` calls make the SQL visible and educational.

**AJAX for favorites/watchlist** — Rather than a full page reload every time a user clicks ❤ or 📌, JavaScript `fetch()` sends a POST to the Flask route and updates the button state client-side. This gives a much better user experience and demonstrates the JavaScript skills from CS50x Week 8.

**Recommendation algorithm** — Rather than a complex ML model, the recommendation engine counts genres across a user's favorites and queries TMDb's `/discover/movie` endpoint with the most-represented genre. This is simple, understandable, and genuinely useful — it fits within the scope of a student project while delivering real value.

**Dark mode as default** — The film industry is inherently dark-mode-native (cinema, OLED screens, late-night watching). The dark palette feels appropriate for a movie platform, but light mode is fully supported for users who prefer it.

---

## How to Run

1. Clone or download the project folder.
2. Install dependencies: `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and add your TMDb API key and a secret key.
4. Run: `flask run` (or `python app.py`)
5. Open `http://127.0.0.1:5000` in your browser.

Get a free TMDb API key at: https://www.themoviedb.org/settings/api

---

## Acknowledgements

- Movie data: [The Movie Database (TMDb)](https://www.themoviedb.org)
- Typefaces: [Google Fonts — Inter & Playfair Display](https://fonts.google.com)

*This product uses the TMDb API but is not endorsed or certified by TMDb.*

/* ══════════════════════════════════════════════════════════
   Adix-M-HUB  –  main.js
══════════════════════════════════════════════════════════ */

// ── Dark / Light Mode ──────────────────────────────────────────
const html = document.documentElement;
const themeToggle = document.getElementById('themeToggle');

function applyTheme(theme) {
  html.setAttribute('data-theme', theme);
  localStorage.setItem('adix-theme', theme);
  if (themeToggle) {
    themeToggle.innerHTML = theme === 'dark'
      ? `<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" fill="currentColor" viewBox="0 0 16 16">
           <path d="M8 11a3 3 0 1 1 0-6 3 3 0 0 1 0 6m0 1a4 4 0 1 0 0-8 4 4 0 0 0 0 8M8 0a.5.5 0 0 1 .5.5v2a.5.5 0 0 1-1 0v-2A.5.5 0 0 1 8 0m0 13a.5.5 0 0 1 .5.5v2a.5.5 0 0 1-1 0v-2A.5.5 0 0 1 8 13m8-5a.5.5 0 0 1-.5.5h-2a.5.5 0 0 1 0-1h2a.5.5 0 0 1 .5.5M3 8a.5.5 0 0 1-.5.5h-2a.5.5 0 0 1 0-1h2A.5.5 0 0 1 3 8m10.657-5.657a.5.5 0 0 1 0 .707l-1.414 1.415a.5.5 0 1 1-.707-.708l1.414-1.414a.5.5 0 0 1 .707 0m-9.193 9.193a.5.5 0 0 1 0 .707L3.05 13.657a.5.5 0 0 1-.707-.707l1.414-1.414a.5.5 0 0 1 .707 0m9.193 2.121a.5.5 0 0 1-.707 0l-1.414-1.414a.5.5 0 0 1 .707-.707l1.414 1.414a.5.5 0 0 1 0 .707M4.464 4.465a.5.5 0 0 1-.707 0L2.343 3.05a.5.5 0 1 1 .707-.707l1.414 1.414a.5.5 0 0 1 0 .707"/>
         </svg>`
      : `<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" fill="currentColor" viewBox="0 0 16 16">
           <path d="M6 .278a.77.77 0 0 1 .08.858 7.2 7.2 0 0 0-.878 3.46c0 4.021 3.278 7.277 7.318 7.277q.792-.001 1.533-.16a.79.79 0 0 1 .81.316.73.73 0 0 1-.031.893A8.35 8.35 0 0 1 8.344 16C3.734 16 0 12.286 0 7.71 0 4.266 2.114 1.312 5.124.06A.75.75 0 0 1 6 .278"/>
         </svg>`;
  }
}

(function initTheme() {
  const saved = localStorage.getItem('adix-theme') || 'dark';
  applyTheme(saved);
})();

if (themeToggle) {
  themeToggle.addEventListener('click', () => {
    const current = html.getAttribute('data-theme') || 'dark';
    applyTheme(current === 'dark' ? 'light' : 'dark');
  });
}

// ── Mobile Nav ─────────────────────────────────────────────────
const hamburger = document.getElementById('hamburger');
const navLinks  = document.getElementById('navLinks');
if (hamburger && navLinks) {
  hamburger.addEventListener('click', () => {
    navLinks.classList.toggle('open');
  });
}

// ── Flash toasts auto-dismiss ──────────────────────────────────
document.querySelectorAll('.flash-toast').forEach(toast => {
  setTimeout(() => {
    toast.style.animation = 'fadeOut 0.4s ease forwards';
    setTimeout(() => toast.remove(), 400);
  }, 4000);
  toast.addEventListener('click', () => toast.remove());
});

// ── Favorite toggle ────────────────────────────────────────────
function initFavoriteBtn() {
  const btn = document.getElementById('favBtn');
  if (!btn) return;
  const movieId = btn.dataset.movieId;

  btn.addEventListener('click', async () => {
    try {
      const res  = await fetch(`/toggle_favorite/${movieId}`, { method: 'POST' });
      const data = await res.json();
      if (data.status === 'added') {
        btn.classList.add('active');
        btn.innerHTML = heartIcon(true) + ' Favorited';
        showToast('Added to favorites ❤️', 'success');
      } else {
        btn.classList.remove('active');
        btn.innerHTML = heartIcon(false) + ' Favorite';
        showToast('Removed from favorites', 'info');
      }
    } catch {
      showToast('Something went wrong', 'danger');
    }
  });
}

// ── Watchlist toggle ───────────────────────────────────────────
function initWatchlistBtn() {
  const btn = document.getElementById('watchBtn');
  if (!btn) return;
  const movieId = btn.dataset.movieId;

  btn.addEventListener('click', async () => {
    try {
      const res  = await fetch(`/toggle_watchlist/${movieId}`, { method: 'POST' });
      const data = await res.json();
      if (data.status === 'added') {
        btn.classList.add('active');
        btn.innerHTML = bookmarkIcon(true) + ' In Watchlist';
        showToast('Added to watchlist 🎬', 'success');
      } else {
        btn.classList.remove('active');
        btn.innerHTML = bookmarkIcon(false) + ' Watchlist';
        showToast('Removed from watchlist', 'info');
      }
    } catch {
      showToast('Something went wrong', 'danger');
    }
  });
}

// ── Star Rating ────────────────────────────────────────────────
function initStarRating() {
  const hiddenInput = document.getElementById('ratingInput');
  const stars       = document.querySelectorAll('.star-label');
  if (!hiddenInput || !stars.length) return;

  stars.forEach(star => {
    star.addEventListener('click', () => {
      hiddenInput.value = star.dataset.value;
    });
  });
}

// ── Trailer Modal ──────────────────────────────────────────────
function initTrailerModal() {
  const btn     = document.getElementById('trailerBtn');
  const overlay = document.getElementById('trailerModal');
  const closeBtn= document.getElementById('modalClose');
  const frame   = document.getElementById('trailerFrame');
  if (!btn || !overlay) return;

  const trailerKey = btn.dataset.trailerKey;

  btn.addEventListener('click', () => {
    frame.src = `https://www.youtube.com/embed/${trailerKey}?autoplay=1`;
    overlay.classList.add('open');
    document.body.style.overflow = 'hidden';
  });

  function closeModal() {
    overlay.classList.remove('open');
    frame.src = '';
    document.body.style.overflow = '';
  }

  if (closeBtn) closeBtn.addEventListener('click', closeModal);
  overlay.addEventListener('click', e => {
    if (e.target === overlay) closeModal();
  });
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape') closeModal();
  });
}

// ── Hero Slideshow ─────────────────────────────────────────────
function initHeroSlideshow() {
  const slides = document.querySelectorAll('.hero-slide');
  if (slides.length < 2) return;

  let current = 0;
  slides[0].classList.add('active');

  setInterval(() => {
    slides[current].classList.remove('active');
    current = (current + 1) % slides.length;
    slides[current].classList.add('active');
  }, 6000);
}

// ── Navbar search submit on Enter ──────────────────────────────
const navSearchInput = document.getElementById('navSearchInput');
if (navSearchInput) {
  navSearchInput.addEventListener('keydown', e => {
    if (e.key === 'Enter') {
      const q = navSearchInput.value.trim();
      if (q) window.location.href = `/search?q=${encodeURIComponent(q)}`;
    }
  });
}

// ── Toast helper ───────────────────────────────────────────────
function showToast(message, type = 'info') {
  let container = document.querySelector('.flash-container');
  if (!container) {
    container = document.createElement('div');
    container.className = 'flash-container';
    document.body.appendChild(container);
  }

  const colorMap = {
    success: { bg: 'rgba(61,186,122,0.15)', border: 'rgba(61,186,122,0.4)', color: '#3dba7a' },
    danger:  { bg: 'rgba(224,85,85,0.15)',  border: 'rgba(224,85,85,0.4)',  color: '#e05555' },
    info:    { bg: 'rgba(74,144,217,0.15)', border: 'rgba(74,144,217,0.4)', color: '#4a90d9' },
    warning: { bg: 'rgba(232,160,32,0.15)', border: 'rgba(232,160,32,0.4)', color: '#e8a020' },
  };
  const c = colorMap[type] || colorMap.info;

  const toast = document.createElement('div');
  toast.className = 'flash-toast';
  toast.style.cssText = `background:${c.bg};border:1px solid ${c.border};color:${c.color};`;
  toast.textContent = message;
  container.appendChild(toast);

  setTimeout(() => {
    toast.style.animation = 'fadeOut 0.4s ease forwards';
    setTimeout(() => toast.remove(), 400);
  }, 3500);
  toast.addEventListener('click', () => toast.remove());
}

// ── SVG icon helpers ───────────────────────────────────────────
function heartIcon(filled) {
  return filled
    ? `<svg xmlns="http://www.w3.org/2000/svg" width="15" height="15" fill="currentColor" viewBox="0 0 16 16"><path fill-rule="evenodd" d="M8 1.314C12.438-3.248 23.534 4.735 8 15-7.534 4.736 3.562-3.248 8 1.314"/></svg>`
    : `<svg xmlns="http://www.w3.org/2000/svg" width="15" height="15" fill="currentColor" viewBox="0 0 16 16"><path d="m8 2.748-.717-.737C5.6.281 2.514.878 1.4 3.053c-.523 1.023-.641 2.5.314 4.385.92 1.815 2.834 3.989 6.286 6.357 3.452-2.368 5.365-4.542 6.286-6.357.955-1.886.838-3.362.314-4.385C13.486.878 10.4.28 8.717 2.01zM8 15C-7.333 4.868 3.279-3.04 7.824 1.143q.09.083.176.171a3 3 0 0 1 .176-.17C12.72-3.042 23.333 4.867 8 15"/></svg>`;
}

function bookmarkIcon(filled) {
  return filled
    ? `<svg xmlns="http://www.w3.org/2000/svg" width="15" height="15" fill="currentColor" viewBox="0 0 16 16"><path d="M2 2v13.5a.5.5 0 0 0 .74.439L8 13.069l5.26 2.87A.5.5 0 0 0 14 15.5V2a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2"/></svg>`
    : `<svg xmlns="http://www.w3.org/2000/svg" width="15" height="15" fill="currentColor" viewBox="0 0 16 16"><path d="M2 2a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v13.5a.5.5 0 0 1-.777.416L8 13.101l-5.223 2.815A.5.5 0 0 1 2 15.5zm2-1a1 1 0 0 0-1 1v12.566l4.723-2.482a.5.5 0 0 1 .554 0L13 14.566V2a1 1 0 0 0-1-1z"/></svg>`;
}

// ── Init on DOM ready ──────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  initFavoriteBtn();
  initWatchlistBtn();
  initStarRating();
  initTrailerModal();
  initHeroSlideshow();
});

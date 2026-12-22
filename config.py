"""All settings in one place. Edit the values here and restart the app."""
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class Config:
    # Local default. On Render, set env HOST=0.0.0.0 (Render also sets PORT itself).
    HOST = os.environ.get("HOST", "127.0.0.1")
    PORT = int(os.environ.get("PORT", "5000"))
    DATABASE = os.path.join(BASE_DIR, "ddos_guard.db")

    # Detection
    WINDOW_SECONDS = 3          # requests are counted per IP in windows of this size
    HISTORY_WINDOWS = 40        # how many past windows form the baseline
    MIN_HISTORY_WINDOWS = 6     # warm-up: no detection before this many windows ...
    MIN_ACTIVE_WINDOWS = 3      # ... of which at least this many had traffic
    MIN_REQUESTS = 20           # a window below this count is never anomalous
    ZSCORE_THRESHOLD = 3.0
    EWMA_ALPHA = 0.3
    EWMA_L = 3.0                # width of the EWMA control limit
    IQR_MULTIPLIER = 1.5

    # Blocking policy
    AUTO_BLOCK_ENABLED = True
    BLOCK_MIN_TRIGGERS = 3      # detectors that must agree (1-3)
    BLOCK_CONFIRM_WINDOWS = 2   # ... in this many consecutive windows
    BLOCK_SECONDS = 60          # automatic block duration
    UNCERTAIN_BLOCK_SECONDS = 20  # shorter block when client identity is uncertain

    # Rate limiter: temporary HTTP 429, also protects during warm-up
    RATE_LIMIT_REQUESTS = 150
    RATE_LIMIT_SECONDS = 10

    # Network trust. X-Forwarded-For is IGNORED unless the direct peer is listed here.
    TRUSTED_PROXIES = []        # e.g. ["10.0.0.5", "192.168.1.0/24"]
    # Hosted deployment (Render): the platform proxy is the direct peer, so every visitor
    # looks like the same proxy IP. Set env TRUSTED_PROXY_HOPS=1 on Render ONLY, because
    # the proxy appends the real client IP as the last X-Forwarded-For entry. Keep 0 locally.
    TRUSTED_PROXY_HOPS = int(os.environ.get("TRUSTED_PROXY_HOPS", "0"))
    # Never blocked (trusted proxies are also never blocked).
    NEVER_BLOCK = ["127.0.0.1", "::1"]

    # Admin login
    ADMIN_USERNAME = "admin"
    LOGIN_MAX_FAILURES = 5
    LOGIN_LOCK_SECONDS = 60

    RETENTION_HOURS = 24        # old request history is deleted

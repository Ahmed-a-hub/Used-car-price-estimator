"""Settings shared by all the scraping scripts."""

from pathlib import Path

# --- Who we are and how fast we go ---
# An honest name: we do not pretend to be a normal web browser.
USER_AGENT = "UsedCarPriceStudentProject/1.0 (university data science project)"

# Wait a random time between these two values (in seconds) before each request.
MIN_DELAY = 3
MAX_DELAY = 6

# Give up on a page if the site does not answer within this many seconds.
REQUEST_TIMEOUT = 30

# If the site answers with one of these codes, stop the whole run (no retry).
# 403 = forbidden, 429 = too many requests.
STOP_STATUS_CODES = (403, 429)

# --- File paths ---
# This file is in src/scraping/, so the project folder is two levels above it.
PROJECT_DIR = Path(__file__).resolve().parents[2]
RAW_DIR = PROJECT_DIR / "dataset" / "raw"
CACHE_DIR = PROJECT_DIR / "cache"

PAKWHEELS_CSV = RAW_DIR / "pakwheels_raw.csv"
OLX_CSV = RAW_DIR / "olx_raw.csv"
COMBINED_CSV = RAW_DIR / "combined_raw.csv"
SCRAPE_LOG_CSV = RAW_DIR / "scrape_log.csv"

# --- Columns that both scrapers write, in this order ---
COLUMNS = [
    "ad_id", "source", "ad_url", "title", "make", "model", "version", "year",
    "mileage_raw", "fuel_type", "transmission", "engine_raw", "body_type",
    "color", "assembly", "registered_city", "city", "price_raw",
    "ad_date_raw", "scraped_at",
]

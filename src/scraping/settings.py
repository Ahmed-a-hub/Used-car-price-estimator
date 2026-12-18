"""Settings shared by all the scraping scripts."""

from pathlib import Path

# --- Who we are and how fast we go ---
# An honest name: we do not pretend to be a normal web browser.
USER_AGENT = "UsedCarPriceStudentProject/1.0 (university data science project)"

# Wait a random time between these two values (in seconds) before each request.
MIN_DELAY = 3
MAX_DELAY = 6

# CarSwitch stopped answering at the normal speed, so we go slower there.
SLOWER_SITES = {"carswitch.com": (9, 12)}

# Give up on a page if the site does not answer within this many seconds.
REQUEST_TIMEOUT = 30

# If the site answers with one of these codes, stop the whole run (no retry).
# 401 = not authorised, 403 = forbidden, 429 = too many requests,
# 202 = the firewall sent a "please wait" answer instead of the page.
STOP_STATUS_CODES = (202, 401, 403, 429)

# --- File paths ---
# This file is in src/scraping/, so the project folder is two levels above it.
PROJECT_DIR = Path(__file__).resolve().parents[2]
RAW_DIR = PROJECT_DIR / "dataset" / "raw"
CACHE_DIR = PROJECT_DIR / "cache"

MOTORSPK_CSV = RAW_DIR / "motorspk_raw.csv"
CARSWITCH_CSV = RAW_DIR / "carswitch_raw.csv"
COMBINED_CSV = RAW_DIR / "combined_raw.csv"
SCRAPE_LOG_CSV = RAW_DIR / "scrape_log.csv"

# --- Columns that both scrapers write, in this order ---
COLUMNS = [
    "ad_id", "source", "ad_url", "title", "make", "model", "version", "year",
    "mileage_raw", "fuel_type", "transmission", "engine_raw", "body_type",
    "color", "assembly", "registered_city", "city", "price_raw",
    "ad_date_raw", "scraped_at",
]

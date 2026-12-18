"""Downloads pages politely. Both scrapers use these functions.

For every page we: check robots.txt, use the saved copy if we already have one,
wait a few seconds, download, write a line in the log, and stop the whole run
if the website refuses us.
"""

import csv
import hashlib
import random
import time
from datetime import datetime
from urllib.parse import urlsplit

import requests

import settings
from robots_check import is_allowed


class SiteRefused(Exception):
    """The website told us to stop (see STOP_STATUS_CODES in settings.py)."""


session = requests.Session()
session.headers["User-Agent"] = settings.USER_AGENT


def write_row(path, columns, row):
    """Add one row to a CSV file. Writes the column names first if it is new."""
    is_new = not path.exists()
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=columns)
        if is_new:
            writer.writeheader()
        writer.writerow(row)


def now():
    return datetime.now().isoformat(timespec="seconds")


def fetch(url, use_cache=True):
    """Return (page text, time it was downloaded), or (None, None) if it failed."""
    if not is_allowed(url):
        print("robots.txt does not allow", url)
        return None, None

    # The file name is a short code made from the URL, so each URL has one file.
    cache_file = settings.CACHE_DIR / (hashlib.sha256(url.encode()).hexdigest()[:24] + ".html")
    if use_cache and cache_file.exists():
        saved_at = datetime.fromtimestamp(cache_file.stat().st_mtime)
        return cache_file.read_text(encoding="utf-8"), saved_at.isoformat(timespec="seconds")

    delays = settings.SLOWER_SITES.get(urlsplit(url).netloc,
                                       (settings.MIN_DELAY, settings.MAX_DELAY))
    time.sleep(random.uniform(*delays))
    try:
        response = session.get(url, timeout=settings.REQUEST_TIMEOUT)
        status = response.status_code
    except requests.RequestException as error:
        status = type(error).__name__  # for example "ConnectTimeout"

    time_now = now()
    write_row(settings.SCRAPE_LOG_CSV, ["url", "status", "time"],
              {"url": url, "status": status, "time": time_now})

    if status in settings.STOP_STATUS_CODES:
        raise SiteRefused(f"HTTP {status} from {url}")
    if status != 200:
        print("Skipped:", status, url)
        return None, None

    if use_cache:
        settings.CACHE_DIR.mkdir(exist_ok=True)
        cache_file.write_text(response.text, encoding="utf-8")
    return response.text, time_now


def scrape_ads(ads, parse_ad, csv_path, limit, resume):
    """Open each ad, read its fields and save one row per ad.

    ads       list of (ad_id, url)
    parse_ad  function that turns (url, page html) into a dictionary of fields
    """
    done = set()
    if resume and csv_path.exists():
        with open(csv_path, newline="", encoding="utf-8") as file:
            done = {row["ad_id"] for row in csv.DictReader(file)}
        print(f"Resuming: {len(done)} ads are already saved.")
    elif csv_path.exists():
        csv_path.unlink()  # start again; cached pages are not downloaded twice

    todo = [(ad_id, url) for ad_id, url in ads if ad_id not in done]
    if limit is not None:
        todo = todo[:limit]
    print(f"{len(ads)} ads found, {len(todo)} to open in this run.")

    saved = failures = 0
    for ad_id, url in todo:
        html, scraped_at = fetch(url)
        fields = parse_ad(url, html) if html else None
        if fields is None:
            failures += 1
            if failures == 10:  # something is wrong: stop and let a person look
                raise SystemExit("10 ads in a row failed. Stopped.")
            continue
        failures = 0
        row = dict.fromkeys(settings.COLUMNS, "")
        row.update(fields, ad_id=ad_id, ad_url=url, scraped_at=scraped_at)
        write_row(csv_path, settings.COLUMNS, row)
        saved += 1
        if saved % 50 == 0:
            print(f"{saved} of {len(todo)} saved", flush=True)
    print(f"Finished: {saved} ads saved to {csv_path.name}.")

"""Collects used-car ads from Motors.pk (Pakistan).

Run:  python src/scraping/motorspk_scraper.py --limit 20
      python src/scraping/motorspk_scraper.py --resume
"""

import argparse
import re

from bs4 import BeautifulSoup

import settings
from polite_fetch import SiteRefused, fetch, scrape_ads

# The "Next" button on the used-car page opens this address. It returns a few ads
# that are older than last_id.
LIST_URL = (
    "https://www.motors.pk/load-content.php?priceTo=150000000&priceFrom=100000"
    "&year_to=2027&year_from=1950&city=&model=Any+Model&make=Any+Make&last_id={}"
)
START_ID = 99999999  # bigger than any real ad ID, so we start at the newest ad

# The name of each detail on the ad page, and the column we save it in.
LABELS = {
    "Demand": "price_raw",
    "Model": "model",
    "Year": "year",
    "Mileage": "mileage_raw",
    "City": "city",
    "Transmission": "transmission",
    "Exterior color": "color",
    "Engine Fuel": "fuel_type",
}


def find_ads(limit):
    """Press "Next" again and again and collect the ID and link of every ad."""
    ads = {}
    last_id = START_ID
    while limit is None or len(ads) < limit:
        html, _ = fetch(LIST_URL.format(last_id), use_cache=False)
        if html is None:
            raise SystemExit("Could not read the list of ads. Stopped.")
        page = BeautifulSoup(html, "lxml")
        for link in page.select("a[href*='/used-cars/']"):
            match = re.search(r"-(\d+)\.htm$", link["href"])
            if match:
                ads[match.group(1)] = link["href"]

        next_id = page.select_one("#next-last-id")
        has_more = page.select_one("#has-more")
        if not next_id or not has_more or has_more["value"] != "1":
            break
        if int(next_id["value"]) >= last_id:  # safety: IDs must always go down
            break
        last_id = int(next_id["value"])
    return list(ads.items())


def parse_ad(url, html):
    """Read the fields of one ad page."""
    page = BeautifulSoup(html, "lxml")
    fields = {"source": "motorspk"}

    for row in page.select("div.row"):
        label = row.select_one(".detail-label")
        value = row.select_one(".text00")
        column = LABELS.get(label.get_text(" ", strip=True)) if label else None
        if column and value:
            fields[column] = value.get_text(" ", strip=True)

    if "price_raw" not in fields:
        return None  # not a normal ad page

    # The title looks like "Toyota Corolla 2014 For Sale in Karachi".
    # The make is the part before the model.
    title = page.find("h1")
    fields["title"] = title.get_text(" ", strip=True) if title else ""
    before_year = fields["title"].split(f" {fields.get('year')} ")[0]
    fields["make"] = before_year.removesuffix(fields.get("model", "")).strip()
    return fields


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, help="open at most this many ads")
    parser.add_argument("--resume", action="store_true", help="continue an earlier run")
    args = parser.parse_args()
    try:
        # With --resume we need the whole list, because the first ads are done.
        ads = find_ads(None if args.resume else args.limit)
        scrape_ads(ads, parse_ad, settings.MOTORSPK_CSV, args.limit, args.resume)
    except SiteRefused as error:
        raise SystemExit(f"The website refused us, so we stopped: {error}")

"""Collects used-car ads from CarSwitch (United Arab Emirates).

Run:  python src/scraping/carswitch_scraper.py --limit 20
      python src/scraping/carswitch_scraper.py --resume
"""

import argparse
import json
import re

from bs4 import BeautifulSoup

import settings
from polite_fetch import SiteRefused, fetch, scrape_ads

# This sitemap is listed in CarSwitch's robots.txt. It has a link to every ad.
SITEMAP_URL = "https://carswitch.com/sitemap/detail_pages.xml"


def find_ads():
    """Read the ad links from the sitemap. /ar/ links are Arabic copies."""
    xml, _ = fetch(SITEMAP_URL)
    if xml is None:
        raise SystemExit("Could not read the sitemap. Stopped.")
    links = re.findall(r"<loc>(.*?)</loc>", xml)
    return [(link.split("/")[-1], link) for link in links if "/ar/" not in link]


def parse_ad(url, html):
    """Read the fields of one ad page.

    The page contains the car's details as JSON (the schema.org "Car" format,
    made for search engines), so we read that instead of the visible text.
    """
    car = None
    for script in BeautifulSoup(html, "lxml").select("script[type='application/ld+json']"):
        data = json.loads(script.string or "{}")
        if isinstance(data, dict) and "Car" in data.get("@type", []):
            car = data
    if car is None or not car.get("offers"):
        return None

    offer = car["offers"][0]
    engine = car.get("vehicleEngine", {})
    mileage = car.get("mileageFromOdometer", {}).get("value")
    brand = car.get("brand") or [{}]
    # The first "createdAt" in the page is the date when this ad was created.
    created = re.search(r'\\?"createdAt\\?":\\?"(\d{4}-\d\d-\d\dT[\d:.]+Z)', html)

    return {
        "source": "carswitch",
        "title": car.get("name"),
        "make": brand[0].get("name"),
        "model": car.get("model"),
        "version": car.get("vehicleConfiguration"),
        "year": car.get("vehicleModelDate"),
        "mileage_raw": f"{mileage} KM" if mileage else "",
        "fuel_type": engine.get("fuelType"),
        "transmission": car.get("vehicleTransmission"),
        "engine_raw": f"{engine['engineDisplacement']} L" if engine.get("engineDisplacement") else "",
        "body_type": car.get("bodyType"),
        "color": car.get("color"),
        "city": url.split("/")[3],  # .../dubai/used-car/...
        "price_raw": f"{offer.get('priceCurrency')} {offer.get('price')}",
        "ad_date_raw": created.group(1) if created else "",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, help="open at most this many ads")
    parser.add_argument("--resume", action="store_true", help="continue an earlier run")
    args = parser.parse_args()
    try:
        scrape_ads(find_ads(), parse_ad, settings.CARSWITCH_CSV, args.limit, args.resume)
    except SiteRefused as error:
        raise SystemExit(f"The website refused us, so we stopped: {error}")

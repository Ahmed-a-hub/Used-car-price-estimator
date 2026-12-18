"""Checks robots.txt to see which URLs we are allowed to open.

robots.txt is a file where a website tells automated programs which pages they
may visit. Both our websites use wildcards in their rules:
    *  means "any characters"
    $  means "the URL must end here"
Python's built-in parser has not always supported these, so we match them here.

Run it with:  python src/scraping/robots_check.py
"""

import re
from functools import lru_cache
from urllib.parse import urlsplit

import requests

from settings import REQUEST_TIMEOUT, USER_AGENT

# URLs we plan to use, and URLs we must avoid: (url, should it be allowed?)
EXAMPLE_URLS = [
    # PakWheels: the sitemap and the ad pages
    ("https://www.pakwheels.com/used_car_pages_sitemap_index.xml.gz", True),
    ("https://www.pakwheels.com/used_cars_detail_pages_sitemap.xml.gz", True),
    ("https://www.pakwheels.com/used-cars/honda-city-2018-for-sale-in-karachi-12240145", True),
    # PakWheels: things we must not open
    ("https://www.pakwheels.com/used-cars/search/-/?sortby=price-asc", False),
    ("https://www.pakwheels.com/used-cars/search/-/?nf=true", False),
    ("https://www.pakwheels.com/used-cars/search.json", False),
    # OLX: the sitemap and the ad pages
    ("https://www.olx.com.pk/sitemaps/ads-index.xml", True),
    ("https://www.olx.com.pk/sitemaps/ads-cars-1.xml", True),
    ("https://www.olx.com.pk/item/toyota-raize-2020-iid-1122490098", True),
    # OLX: things we must not open
    ("https://www.olx.com.pk/api/listing", False),
    ("https://www.olx.com.pk/cars_c84?filter=year_between_2015_to_2020", False),
    ("https://www.olx.com.pk/profile/example", False),
]


def parse_rules(robots_text):
    """Return the rules for all robots ("User-agent: *") as (allowed, pattern)."""
    # We only read the "*" group because neither site has rules for our own name.
    rules = []
    agents = []
    last_line_was_agent = False

    for line in robots_text.splitlines():
        line = line.split("#")[0].strip()  # remove comments
        if ":" not in line:
            continue
        key, value = (part.strip() for part in line.split(":", 1))
        key = key.lower()

        if key == "user-agent":
            if not last_line_was_agent:  # a new group starts here
                agents = []
            agents.append(value)
            last_line_was_agent = True
        elif key in ("allow", "disallow"):
            last_line_was_agent = False
            if "*" in agents and value:  # an empty rule means nothing
                rules.append((key == "allow", value))
    return rules


def rule_matches(pattern, path):
    """True if a robots.txt pattern matches the start of the path."""
    must_end = pattern.endswith("$")
    regex = ".*".join(re.escape(part) for part in pattern.rstrip("$").split("*"))
    return re.match(regex + ("$" if must_end else ""), path) is not None


def path_allowed(rules, path):
    """The longest matching rule wins. If no rule matches, the path is allowed."""
    matches = [(len(pattern), allowed) for allowed, pattern in rules
               if rule_matches(pattern, path)]
    # max() picks the longest rule; on a tie True (allow) beats False.
    return max(matches)[1] if matches else True


@lru_cache  # download robots.txt only once per website in each run
def load_rules(site):
    response = requests.get(site + "/robots.txt", timeout=REQUEST_TIMEOUT,
                            headers={"User-Agent": USER_AGENT})
    # If we cannot read the rules we stop, instead of guessing that it is fine.
    if response.status_code != 200:
        raise RuntimeError(f"{site}/robots.txt returned {response.status_code}")
    return parse_rules(response.text)


def is_allowed(url):
    """True if robots.txt allows us to open this URL. The scrapers call this."""
    parts = urlsplit(url)
    path = parts.path or "/"
    if parts.query:
        path += "?" + parts.query
    return path_allowed(load_rules(f"{parts.scheme}://{parts.netloc}"), path)


def self_check():
    """Small test of our rule matching. It does not use the internet."""
    rules = parse_rules(
        "User-agent: OtherBot\nDisallow: /\n\n"
        "User-agent: *\nAllow: *.js\nDisallow: /*.json$  # comment\n"
        "Disallow: /*?*sortby=*\nDisallow: /api/\nAllow: /api/public\nDisallow:\n"
    )
    assert path_allowed(rules, "/used-cars/ad-1")          # OtherBot's rule ignored
    assert path_allowed(rules, "/app.js")
    assert not path_allowed(rules, "/data.json")
    assert path_allowed(rules, "/data.json-info")          # $ means "ends here"
    assert not path_allowed(rules, "/cars?a=1&sortby=price")
    assert not path_allowed(rules, "/api/listing")
    assert path_allowed(rules, "/api/public/x")            # longest rule wins


if __name__ == "__main__":
    self_check()
    all_as_expected = True
    for url, expected in EXAMPLE_URLS:
        allowed = is_allowed(url)
        note = "" if allowed == expected else "   <-- NOT WHAT WE EXPECTED"
        all_as_expected = all_as_expected and allowed == expected
        print(f"{'ALLOWED' if allowed else 'BLOCKED':8} {url}{note}")
    print("\nAll results are as expected." if all_as_expected
          else "\nSome results are different. Check robots.txt before scraping.")

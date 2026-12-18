# Data sources and permissions

We collect our own data from two Pakistani websites. No ready-made datasets are used.

## Sources

| Source | Website | How we find the ads | What we take |
|---|---|---|---|
| PakWheels | https://www.pakwheels.com | Used-car sitemap listed in robots.txt (`used_car_pages_sitemap_index.xml.gz`) | Details shown on each used-car ad page |
| OLX Pakistan | https://www.olx.com.pk | Ads sitemap listed in robots.txt (`sitemaps/ads-index.xml`, files `ads-cars-1.xml` and `ads-cars-2.xml`) | Details shown on each used-car ad page |

Planned fields from each ad: ad ID, ad link, title, make, model, version, year,
mileage, fuel type, transmission, engine size, body type, colour, assembly,
registered city, city, price and ad date. If a site does not show a field, we
leave it empty.

## robots.txt result

Checked on 2026-12-19 with `python src/scraping/robots_check.py`.

| Site | Page | Result |
|---|---|---|
| PakWheels | Used-car sitemap | Allowed |
| PakWheels | Used-car ad page | Allowed |
| PakWheels | URLs with `sortby=` or `nf=true`, and `.json` URLs | Blocked |
| OLX | Ads sitemap and cars sitemap | Allowed |
| OLX | Ad page (`/item/...`) | Allowed |
| OLX | `/api/`, `/profile/` and car filter URLs | Blocked |

Notes:

- PakWheels robots.txt does not block every `?page=` URL. It only lists one
  specific page. We still do not use paginated search pages, because the sitemap
  already gives us the ad links.
- robots.txt is not the same as the Terms of Service. Both must be checked.

## Rate limit

- One request at a time for each website, with a random wait of 3 to 6 seconds
  between requests.
- If a site answers with HTTP 403 (forbidden) or 429 (too many requests), the
  scraper stops and does not retry.
- Downloaded pages are saved in `cache/`, so the same page is not downloaded again.
- We do not bypass logins, CAPTCHAs or paywalls.

## Personal data we do not collect

- Seller names
- Phone numbers
- Email addresses
- CNIC numbers
- Exact addresses (we only keep the city)
- Links to seller profiles

Downloaded pages in `cache/` may contain some of this information. That folder
stays on our own computer and is never uploaded to GitHub.

## Terms of Service review

To be filled in by a team member after reading the terms on each website.

| Source | ToS page link | What it says about automated access | Checked by | Date |
|---|---|---|---|---|
| PakWheels | | | | |
| OLX Pakistan | | | | |

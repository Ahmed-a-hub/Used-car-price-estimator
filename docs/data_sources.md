# Data sources and permissions

We collect our own data from two used-car websites. No ready-made datasets are used.

## Sources

| Source | Country | How we find the ads | What we take |
|---|---|---|---|
| Motors.pk (https://www.motors.pk) | Pakistan | The site's own "Next" button address (`load-content.php`) | Details shown on each used-car ad page |
| CarSwitch (https://carswitch.com) | United Arab Emirates | Ads sitemap listed in robots.txt (`sitemap/detail_pages.xml`), English pages only | Car details in the page's public schema.org data, plus the ad's creation date |

Fields from each ad: ad ID, ad link, title, make, model, version, year, mileage,
fuel type, transmission, engine size, body type, colour, city, price and ad date.
If a site does not show a field, we leave it empty.

## Why we did not use PakWheels and OLX

Our first plan was PakWheels and OLX Pakistan. Their robots.txt files allow ad
pages, but robots.txt is not the same as the Terms of Service:

- **PakWheels:** the terms (https://www.pakwheels.com/main/terms) say users must not
  access the website "through automated means including robot, deep link, page scrape
  etc."
- **OLX Pakistan:** the home page answered our scraper with HTTP 401 (not
  authorised), and we could not find and read its terms.

We also rejected these sites after reading their terms or robots.txt:

| Site | Reason |
|---|---|
| Gari.pk | Terms forbid "automated means including robot, deep link, page scrape" |
| FameWheels | Terms forbid using the site through "unfair automated means" |
| DrivePK | Terms forbid access "by any means other than through the interface" |
| Autohub.pk, SBT Japan, Be Forward, Every Car, Royal Trading, SAT Japan | Terms forbid copying or using the site's content |
| Autocom Japan, JDMBuySell | Terms forbid automatic data collection |
| PicknBuy24 | Terms allow personal use of its information only |
| Japan Partner | robots.txt says `ai-train=no`, and we will train models later |
| Car Junction | Terms are fine, but 7 of the 8 pages we sampled show no price |
| CarMandi | Too few ads (about 300 pages) |

**CarSwitch stopped us.** At the normal speed it answered with HTTP 202 instead of the
page. We waited and tried once more at 9 to 12 seconds per page, and it did the same
after a few minutes. We did not try to get around this. We keep only the ads it had
already given us, and we will not continue without its permission.

**Limitation:** Motors.pk has only a few hundred live ads and CarSwitch gave us only a
few, so we do not yet have the 2,500 records the course asks for. The CarSwitch ads are
the first ones in its sitemap (mostly the oldest), so they do not represent the whole
site. The two markets have different taxes, import rules and prices. We
keep a `country` column and never treat a UAE price as a Pakistani price.

## robots.txt result

Checked on 2026-12-19 with `python src/scraping/robots_check.py`.

| Site | Page | Result |
|---|---|---|
| Motors.pk | List of ads (`load-content.php`) | Allowed |
| Motors.pk | Used-car ad page | Allowed |
| Motors.pk | Login page (`auth.php`) | Blocked |
| CarSwitch | Ads sitemap | Allowed |
| CarSwitch | Used-car ad page | Allowed |
| CarSwitch | Search pages with sorting or filters | Blocked |

## Rate limit

- One request at a time for each website, with a random wait of 3 to 6 seconds
  before each request. CarSwitch stopped answering at that speed (HTTP 202), so we
  wait 9 to 12 seconds there.
- If a site answers with HTTP 202, 401, 403 or 429, the scraper stops and does not retry.
- Downloaded ad pages are saved in `cache/`, so the same page is not downloaded again.
- We do not bypass logins, CAPTCHAs or paywalls, and we do not pretend to be a
  normal web browser.

## Personal data we do not collect

- Seller names
- Phone numbers
- Email addresses
- CNIC numbers
- Exact addresses (we only keep the city)
- Links to seller profiles

Downloaded pages in `cache/` may contain some of this information. That folder stays
on our own computer and is never uploaded to GitHub.

## Terms of Service review

| Source | ToS page link | What it says about automated access | Checked by | Date |
|---|---|---|---|---|
| Motors.pk | https://www.motors.pk/terms.php | No rule about automated access or copying listing facts. Section 8 protects the site's design, branding, text and original materials, so we do not take photos or descriptions. | Claude Code (AI assistant); to be confirmed by a team member | 2026-12-19 |
| CarSwitch | https://carswitch.com/termsandconditions | No rule about automated access or copying listing facts. | Claude Code (AI assistant); to be confirmed by a team member | 2026-12-19 |

"No rule against it" is not the same as written permission. If either site asks us to
stop or to remove the data, we will do so.

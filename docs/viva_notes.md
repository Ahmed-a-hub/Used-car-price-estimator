# Viva notes

Short answers in simple words. Numbers change when we add data, so check the latest ones in
`dataset/processed/cleaning_log.csv` and `docs/figures/key_findings.txt`.

## Sources and permission

**Why not PakWheels or OLX?** PakWheels' Terms of Service forbid automated access. OLX answered our
scraper with HTTP 401 (not authorised). `docs/data_sources.md` lists all the sites we checked.

**What is robots.txt?** A file where a website tells programs which pages they may open.
`robots_check.py` reads it before we open any page.

**Is robots.txt enough?** No. It is about crawling. The Terms of Service are the rules of use. We check both.

**How does `robots_check.py` decide?** It finds all rules that match the URL. The longest rule wins. If
"allow" and "disallow" are equally long, "allow" wins. If no rule matches, the page is allowed.

**Why do we have fewer than 2,500 ads?** Large Pakistani sites forbid scraping, Motors.pk is small, and
CarSwitch stopped answering us (HTTP 202). We slowed down once, it stopped us again, and we respected that.
We did not invent data to fill the gap.

## Scrapers

**Motors.pk:** we use the address behind the "Next" button to list ads, then read the Details box of each ad.

**CarSwitch:** we read ad links from the sitemap. Each page has the car's details as JSON in the schema.org
format, so we read that instead of the visible text. It is more reliable.

**What does `polite_fetch.py` do?** Checks robots.txt, uses the saved copy if we have one, waits, downloads,
writes a log line, and stops if the website refuses us.

**What is the cache for?** We never download the same ad page twice, even if we run the scraper again.

**What personal data do we save?** None. No names, phone numbers, emails or exact addresses.

## Cleaning decisions

| Decision | Why |
|---|---|
| Use the first number in the price text | It is the exact price. The "Lacs" number is rounded |
| Convert AED to PKR at one fixed rate | Both countries get one unit. It is not the price after import |
| Use the middle of a mileage range | It is the fairest single guess, and we mark it as an estimate |
| Remove ads without price, make, model or year | Guessing them would be inventing data |
| Write "Unknown" for other missing text | The rest of the ad is still useful |
| Fill engine size with the median of the same model in the same country | The median ignores unusual cars, and engines differ between countries |
| Remove prices below PKR 100,000, mileage above 1,000,000 km and future years | These are mistakes |
| Allow next year's model year | New models are sold before the year starts |

## Outliers

**How does the IQR rule work?** Q1 and Q3 cut off the lowest and highest quarter of the values. IQR = Q3 - Q1.
Anything more than 1.5 x IQR outside Q1 or Q3 is flagged.

**Why did we keep the flagged cars?** They are mostly luxury or nearly new cars, which are real. We use medians
and a log scale so that they do not control the results.

**Why separately for each country?** One limit for two markets would flag normal cars in the more expensive market.

## EDA

**Why a log scale?** Prices go from a few lakh to several crore. A log scale lets us see cheap and expensive cars
in one chart.

**Why Spearman correlation?** It uses ranks, so a few very expensive cars cannot control the result.

**Does age lower the price?** Older cars are cheaper in both countries (negative correlation). It shows a link
and does not prove the cause, because the cars at each age are different models.

**Why is mileage weak in Pakistan?** Motors.pk only gives wide ranges, so the mileage is not exact. Some sellers
may also give a wrong mileage.

**Can the ads-per-month chart show demand?** No. Sold cars are removed, so we only see what is still online. We
also read the oldest links first.

## Limits we should say openly

- The number of ads is below the course requirement until more data is added.
- These are asking prices, not sale prices.
- The UAE is a different market and must not be used to price Pakistani cars.
- The UAE ads are a small part of CarSwitch, and they are the oldest ads, so they do not represent the whole site.

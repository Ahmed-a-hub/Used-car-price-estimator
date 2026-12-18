# Data dictionary

File: `dataset/processed/used_cars_clean.csv`. One row is one used-car ad.

| Column | Type | Meaning | Example |
|---|---|---|---|
| `ad_id` | text | ID of the ad on its website | 8446 |
| `source` | category | Website: `motorspk` or `carswitch` | motorspk |
| `country` | category | Country of the ad | Pakistan |
| `make` | category | Car maker, one spelling for each | Toyota |
| `model` | category | Car model | Corolla |
| `version` | text | Trim or variant. "Unknown" for Motors.pk | GXL TURBO |
| `year` | number | Model year | 2014 |
| `car_age` | number | Years since the model year, at collection time | 12 |
| `mileage_km` | number | Distance driven in km. Middle of the range for Motors.pk | 150000 |
| `mileage_is_estimate` | true/false | True if the website only gave a mileage range | True |
| `fuel_type` | category | Petrol, Diesel, Hybrid, CNG, LPG or Electric | Petrol |
| `transmission` | category | Automatic or Manual | Manual |
| `engine_cc` | number | Engine size in cc. Empty if unknown or electric | 2400 |
| `body_type` | category | Body shape. "Unknown" for Motors.pk | SUV |
| `color` | category | Outside colour | Black |
| `city` | category | City of the ad | Karachi |
| `price_local` | number | Asking price in the local currency | 2800000 |
| `currency` | category | Currency of `price_local`: PKR or AED | PKR |
| `price_pkr` | number | Asking price in rupees (**main target**) | 2800000 |
| `price_lakh` | number | `price_pkr` divided by 100,000 | 28.0 |
| `ad_date` | date | Day the ad was created. Empty for Motors.pk | 2026-10-10 |
| `ad_month` | text | Month of `ad_date` | 2026-10 |

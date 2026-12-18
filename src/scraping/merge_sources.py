"""Puts the raw ads from both websites into one file.

Run:  python src/scraping/merge_sources.py
"""

import pandas as pd

import settings

# dtype=str keeps every value exactly as the scraper saved it.
files = [settings.MOTORSPK_CSV, settings.CARSWITCH_CSV]
parts = [pd.read_csv(file, dtype=str, keep_default_na=False) for file in files]

for file, part in zip(files, parts):
    if list(part.columns) != settings.COLUMNS:
        raise SystemExit(f"{file.name} does not have the expected columns.")

combined = pd.concat(parts, ignore_index=True)
combined.to_csv(settings.COMBINED_CSV, index=False)

print("Ads per source:")
print(combined["source"].value_counts().to_string())
print("Total:", len(combined))

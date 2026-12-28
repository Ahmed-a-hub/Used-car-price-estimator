"""Builds backend/data/insights.json, the numbers behind the Market Insights charts.

Run it again only if the dataset or the results change:  python backend/scripts/build_insights.py
"""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
ads = pd.read_csv(ROOT / "dataset/processed/used_cars_clean.csv")
meta = json.loads((ROOT / "models/model_metadata.json").read_text(encoding="utf-8"))
tuning = pd.read_csv(ROOT / "results/tuning_comparison_before_after.csv")

# The two countries have different taxes and prices, so averages by make, fuel and gearbox use Pakistani ads only.
pakistan = ads[ads["country"] == "Pakistan"]


def price_by(table, column):
    """Average and median price (lakh PKR) and number of ads for each group."""
    result = table.groupby(column)["price_lakh"].agg(average_lakh="mean", median_lakh="median", ads="count")
    return result.round(1).reset_index().rename(columns={column: "name"})


def count_by(series, top=None):
    counts = series.value_counts().rename_axis("name").reset_index(name="ads")
    return counts.head(top) if top else counts


def records(table):
    return json.loads(table.to_json(orient="records"))


# Average price by make: the 10 makes with the most ads, most expensive first.
top_makes = price_by(pakistan, "make").nlargest(10, "ads").sort_values("average_lakh", ascending=False)

# Price vs age: groups of ages, because a single age often has only one or two cars.
age_labels = ["0-3", "4-6", "7-9", "10-12", "13-15", "16-20", "21-25", "26+"]
age_group = pd.cut(ads["car_age"], [-1, 3, 6, 9, 12, 15, 20, 25, 100], labels=age_labels)
by_age = ads.groupby([age_group, "country"], observed=False)["price_lakh"].agg(["median", "count"]).unstack()
price_vs_age = [
    {"age": age, **{f"{country.lower()}_{key}": (None if pd.isna(row[(stat, country)]) else round(float(row[(stat, country)]), 1))
                    for country in ("Pakistan", "UAE") for stat, key in (("median", "lakh"), ("count", "ads"))}}
    for age, row in by_age.iterrows()
]

for row in price_vs_age:
    row["pakistan_ads"], row["uae_ads"] = int(row["pakistan_ads"]), int(row["uae_ads"])

dated = ads.dropna(subset=["ad_date"])
# Months without ads must show as 0, not disappear from the chart.
months = pd.period_range(dated["ad_month"].min(), dated["ad_month"].max(), freq="M").astype(str)
per_month = dated["ad_month"].value_counts().reindex(months, fill_value=0)
insights = {
    "total_ads": len(ads),
    "ads_per_source": [
        {"name": "Motors.pk", "country": "Pakistan", "ads": int((ads["source"] == "motorspk").sum())},
        {"name": "CarSwitch", "country": "UAE", "ads": int((ads["source"] == "carswitch").sum())},
    ],
    # Motors.pk does not show ad dates, so dates exist for the CarSwitch (UAE) ads only.
    "ad_dates": {"first": dated["ad_date"].min(), "last": dated["ad_date"].max(), "ads_with_date": len(dated),
                 "scraped": "December 2026"},
    "price_by_make": records(top_makes),
    "price_vs_age": price_vs_age,
    "price_by_fuel": records(price_by(pakistan, "fuel_type").sort_values("ads", ascending=False)),
    "price_by_transmission": records(price_by(pakistan, "transmission").sort_values("ads", ascending=False)),
    "ads_by_city": records(count_by(ads.loc[ads["city"] != "Unknown", "city"], 10)),
    "top_models": records(count_by(ads["make"] + " " + ads["model"], 10)),
    "ads_per_month": [{"name": month, "ads": int(count)} for month, count in per_month.items()],
    "model": {
        "name": meta["model_name"],
        "features": meta["features"],
        "train_rows": meta["train_rows"],
        "test_rows": meta["test_rows"],
        "mae_lakh": round(meta["test_metrics"]["MAE_pkr"] / 100_000, 1),
        "rmse_lakh": round(meta["test_metrics"]["RMSE_pkr"] / 100_000, 1),
        "r2": meta["test_metrics"]["R2"],
        "mape_pct": meta["test_metrics"]["MAPE_pct"],
        "median_pct_error": meta["test_metrics"]["Median_pct_error"],
    },
    "tuning": [
        {"model": row["Model"], "before_lakh": round(row["MAE_before_pkr"] / 100_000, 1),
         "after_lakh": round(row["MAE_after_pkr"] / 100_000, 1), "improvement_pct": row["Improvement_pct"],
         "r2_before": row["R2_before"], "r2_after": row["R2_after"]}
        for _, row in tuning.iterrows()
    ],
}

output = ROOT / "backend/data/insights.json"
# allow_nan=False: stop here if a missing value would create invalid JSON.
output.write_text(json.dumps(insights, indent=2, ensure_ascii=False, allow_nan=False), encoding="utf-8")
print("Saved", output.relative_to(ROOT))

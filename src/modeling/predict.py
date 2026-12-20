"""Predict the asking price of one used car with the saved model.

Example (from the project folder):
    python src/modeling/predict.py --make Toyota --model Corolla --year 2015 --mileage 90000

Options you leave out (city, colour, fuel, ...) get the most common value from the training data.
The script also prints warnings when the prediction should not be trusted (rules from Deliverable 2).
"""
import argparse
import json
from pathlib import Path

import joblib
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
MODEL = joblib.load(ROOT / "models/final_price_model.joblib")
META = json.loads((ROOT / "models/model_metadata.json").read_text())


def trust_warnings(car):
    """Reasons why this prediction should not be trusted (empty list = no known problem)."""
    warnings = []
    counts = {(row["make"], row["model"]): row["count"] for row in META["make_model_counts"]}
    seen = counts.get((car["make"], car["model"]), 0)
    if seen < META["preprocessing"]["rare_category_min_ads"]:
        warnings.append(f"only {seen} training ads for {car['make']} {car['model']}")
    first, last = META["training_ranges"]["year"]
    if not first <= car["year"] <= last:
        warnings.append(f"year {car['year']} is outside the training years {first}-{last}")
    if car["mileage_km"] > META["training_ranges"]["mileage_km"][1]:
        warnings.append("mileage is higher than any car in the training data")
    if car["country"] == "UAE":
        warnings.append("few UAE cars in the training data: rough guide only")
    return warnings


def predict_price(car):
    """car: dict with make, model, year, mileage_km and optionally the other features."""
    car = {**META["defaults"], "engine_cc": None, **car}
    row = pd.DataFrame([car])
    # The same two derived features as in the notebook.
    row["car_age"] = META["reference_year"] - row["year"]
    row["mileage_per_year"] = row["mileage_km"] / row["car_age"].clip(lower=1)
    row["engine_cc"] = pd.to_numeric(row["engine_cc"])
    price = float(MODEL.predict(row[META["features"]])[0])
    low, high = META["training_ranges"]["price_pkr"]
    warnings = trust_warnings(car)
    if not low <= price <= high:
        warnings.append("predicted price is outside the training price range")
    return {"price_pkr": round(price), "price_lakh": round(price / 100_000, 1), "warnings": warnings}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Predict the asking price of one used car.")
    parser.add_argument("--make", required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--year", type=int, required=True)
    parser.add_argument("--mileage", type=float, required=True, dest="mileage_km")
    for name in ["country", "fuel_type", "transmission", "city", "color"]:
        parser.add_argument(f"--{name.replace('_', '-')}", dest=name)
    parser.add_argument("--engine-cc", type=float, dest="engine_cc")
    given = {key: value for key, value in vars(parser.parse_args()).items() if value is not None}

    result = predict_price(given)
    print(f"Estimated asking price: PKR {result['price_pkr']:,} ({result['price_lakh']} lakh)")
    for warning in result["warnings"]:
        print("Warning:", warning)

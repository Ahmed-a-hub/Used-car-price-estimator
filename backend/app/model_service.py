"""Loads the saved Deliverable 2 model once and turns a car into a price with warnings.

The model is NOT trained here. We only load it and use it.
"""
import json
from pathlib import Path

import joblib
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]

# Python runs this file once, when the app starts, so the model is loaded only once.
MODEL = joblib.load(ROOT / "models/final_price_model.joblib")
META = json.loads((ROOT / "models/model_metadata.json").read_text(encoding="utf-8"))
MAE = META["test_metrics"]["MAE_pkr"]
MIN_ADS = META["preprocessing"]["rare_category_min_ads"]
RANGES = META["training_ranges"]
LAKH = 100_000

# --- Known values (used for the dropdowns and for validation) ------------------
MODEL_COUNTS = {(row["make"], row["model"]): row["count"] for row in META["make_model_counts"]}
MODELS_BY_MAKE = {}
for known_make, known_model in MODEL_COUNTS:
    MODELS_BY_MAKE.setdefault(known_make, []).append(known_model)

# The one-hot encoder inside the pipeline remembers every category it saw in training.
PREPARE = MODEL.regressor_.named_steps["prepare"]
KNOWN = {
    feature: [str(value) for value in values if value != "Unknown"]
    for feature, values in zip(META["categorical_features"], PREPARE.named_transformers_["text"].categories_)
}

# The clean dataset tells us which cities belong to which country, and how common each city and colour is.
_ads = pd.read_csv(ROOT / "dataset/processed/used_cars_clean.csv", usecols=["country", "city", "color"])
CITIES_BY_COUNTRY = {
    country: sorted(set(group["city"]) & set(KNOWN["city"])) for country, group in _ads.groupby("country")
}
ADS_BY_VALUE = {column: _ads[column].value_counts().to_dict() for column in ("city", "color")}
COMMON_CITY = _ads.groupby("country")["city"].agg(lambda cities: cities.mode()[0]).to_dict()

# The dataset has no "imported" or "luxury" column, so these two short lists are our own choice.
LUXURY_MAKES = {"Audi", "BMW", "Jeep", "Land Rover", "Lexus", "MINI", "Mercedes-Benz", "Porsche", "Tesla", "Volvo"}
IMPORTED_MODELS = {"Airwave", "Belta", "Crown", "DAYZ", "LandCruiser", "Mira", "Passo", "Prado", "Prius",
                   "Terios Kid", "Vezel", "Vitz"}


def fill_optional(car):
    """Fill empty optional text fields. Returns the full car and notes that tell the user what we assumed.

    An empty engine size stays empty: the KNN imputer inside the pipeline fills it from similar cars.
    """
    car, notes = dict(car), []
    if car.get("city") is None:
        car["city"] = COMMON_CITY[car["country"]]
        notes.append(f"City not given: we used {car['city']}.")
    if car.get("color") is None:
        car["color"] = META["defaults"]["color"]
        notes.append(f"Colour not given: we used {car['color']}.")
    if car.get("engine_cc") is None:
        car["engine_cc"] = None
        notes.append("Engine size not given: the model filled it in from similar cars.")
    return car, notes


def to_features(cars):
    """Build the model's input table, with the same two derived features as in the notebook."""
    table = pd.DataFrame(cars)
    table["engine_cc"] = pd.to_numeric(table["engine_cc"])
    table["car_age"] = (META["reference_year"] - table["year"]).clip(lower=0)
    table["mileage_per_year"] = table["mileage_km"] / table["car_age"].clip(lower=1)
    return table[META["features"]]


def predict_prices(cars):
    """Predicted prices in PKR for a list of complete cars."""
    return [float(price) for price in MODEL.predict(to_features(cars))]


def trust_warnings(car, price):
    """Reasons to be careful with this estimate (rules from the Deliverable 2 limitations)."""
    warnings = []
    name = f"{car['make']} {car['model']}"
    seen = MODEL_COUNTS.get((car["make"], car["model"]), 0)
    if seen < MIN_ADS:
        warnings.append(f"Only {seen} {'ad' if seen == 1 else 'ads'} for {name} in our training data. "
                        "Treat this estimate with caution.")
    # The model learned the effect of a rare city or colour from very few cars, so it can be far too big.
    for column, label in (("city", "from"), ("color", "in")):
        count = ADS_BY_VALUE[column].get(car[column], 0)
        if count < MIN_ADS:
            warnings.append(f"Only {count} {'ad' if count == 1 else 'ads'} {label} {car[column]} in our data. "
                            "This can change the estimate too much.")
    first, last = RANGES["year"]
    if not first <= car["year"] <= last:
        warnings.append(f"Year {car['year']} is outside our training data ({first} to {last}).")
    elif META["reference_year"] - car["year"] > 25:
        warnings.append("This car is more than 25 years old. The price of very old cars depends on their condition, "
                        "which the model does not know.")
    if car["mileage_km"] > RANGES["mileage_km"][1]:
        warnings.append(f"The mileage is higher than any car in our training data ({RANGES['mileage_km'][1]:,.0f} km).")
    low, high = RANGES["price_pkr"]
    if not low <= price <= high:
        warnings.append(f"The estimated price is outside our training prices ({low / LAKH:.1f} to {high / LAKH:.0f} lakh).")
    if car["country"] == "UAE":
        warnings.append("We have only a few UAE cars, so this is a rough guide only.")
    if car["make"] in LUXURY_MAKES:
        warnings.append(f"{car['make']} is a luxury make. The model makes its biggest errors on luxury cars.")
    elif car["country"] == "Pakistan" and car["model"] in IMPORTED_MODELS:
        warnings.append(f"{name} is usually imported. Import year and auction grade change the price, "
                        "and the model does not know them.")
    return warnings


def confidence_level(warnings):
    """We never say "High": even without warnings, the average test error is about 37%."""
    return ["Medium", "Low"][len(warnings)] if len(warnings) < 2 else "Very low"


def predict(car):
    car, notes = fill_optional(car)
    price = predict_prices([car])[0]
    # Price range = prediction ± test MAE. For cheap cars the low end would be below zero,
    # so it stops at the cheapest training price.
    low = max(price - MAE, min(price, RANGES["price_pkr"][0]))
    warnings = trust_warnings(car, price)
    return {
        "price_pkr": round(price),
        "price_lakh": round(price / LAKH, 1),
        "range_low_pkr": round(low),
        "range_high_pkr": round(price + MAE),
        "confidence": confidence_level(warnings),
        "warnings": warnings,
        "notes": notes,
    }


# --- Depreciation ----------------------------------------------------------------
KM_PER_YEAR = 15_000


def imputed_engine(car):
    """The engine size the pipeline's KNN imputer would fill in for this car."""
    numbers = PREPARE.named_transformers_["numbers"]
    column = META["numeric_features"].index("engine_cc")
    scaled = numbers.transform(to_features([car])[META["numeric_features"]])[0, column]
    scaler = numbers.named_steps["scale"]
    return scaled * scaler.scale_[column] + scaler.mean_[column]  # undo the scaling


def depreciation(car):
    """Estimated value now and after 1 to 5 years: age +1 and mileage +15,000 km each year."""
    car, notes = fill_optional(car)
    if car["engine_cc"] is None:
        # Keep one engine size for all years. Otherwise the imputer picks a new one as the car gets older.
        car["engine_cc"] = imputed_engine(car)
    # One year older is the same for the model as being built one year earlier.
    future = [{**car, "year": car["year"] - i, "mileage_km": car["mileage_km"] + i * KM_PER_YEAR} for i in range(6)]
    prices = predict_prices(future)
    warnings = trust_warnings(car, prices[0])
    if future[-1]["mileage_km"] > RANGES["mileage_km"][1] >= car["mileage_km"]:
        warnings.append("In later years the mileage goes above our training data, so those values are less reliable.")
    return {
        "years": [
            {"years_from_now": i, "mileage_km": round(future[i]["mileage_km"]), "price_pkr": round(price),
             "price_lakh": round(price / LAKH, 1), "lost_pct": round((1 - price / prices[0]) * 100, 1)}
            for i, price in enumerate(prices)
        ],
        "confidence": confidence_level(warnings),
        "warnings": warnings,
        "notes": notes,
    }


def options():
    """Dropdown values for the frontend forms."""
    return {
        "countries": KNOWN["country"],
        "makes": sorted(MODELS_BY_MAKE, key=str.lower),
        "models_by_make": {make: sorted(models) for make, models in MODELS_BY_MAKE.items()},
        "fuel_types": KNOWN["fuel_type"],
        "transmissions": KNOWN["transmission"],
        "cities_by_country": CITIES_BY_COUNTRY,
        "colors": KNOWN["color"],
    }

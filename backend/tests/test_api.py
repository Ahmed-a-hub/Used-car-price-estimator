"""API tests. Run from the backend folder:  python -m pytest"""
import pytest
from fastapi.testclient import TestClient

from app import model_service
from app.main import app

client = TestClient(app)
CAR = {"country": "Pakistan", "make": "Toyota", "model": "Corolla", "year": 2018, "mileage_km": 90000,
       "fuel_type": "Petrol", "transmission": "Automatic", "engine_cc": 1800, "city": "Karachi", "color": "White"}
REQUIRED = ["country", "make", "model", "year", "mileage_km", "fuel_type", "transmission"]
CAR_ENDPOINTS = ["/api/predict", "/api/depreciation"]


def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_valid_prediction():
    result = client.post("/api/predict", json=CAR).json()
    assert result["price_pkr"] == pytest.approx(3_820_471, abs=5)  # same as the model gives directly
    assert result["range_low_pkr"] < result["price_pkr"] < result["range_high_pkr"]
    assert result["confidence"] == "Medium" and result["warnings"] == []


def test_optional_fields_may_be_empty():
    for empty in (None, ""):
        response = client.post("/api/predict", json=CAR | {"engine_cc": empty, "city": empty, "color": empty})
        assert response.status_code == 200
        assert len(response.json()["notes"]) == 3


@pytest.mark.parametrize("url", CAR_ENDPOINTS)
@pytest.mark.parametrize("field", REQUIRED)
def test_missing_required_field(url, field):
    car = {key: value for key, value in CAR.items() if key != field}
    response = client.post(url, json=car)
    assert response.status_code == 422
    assert "is required" in response.json()["errors"][field]


@pytest.mark.parametrize("url", CAR_ENDPOINTS)
@pytest.mark.parametrize("field, value", [
    ("year", 2050), ("year", 1900), ("year", "abc"), ("mileage_km", -5), ("mileage_km", 2_000_000),
    ("mileage_km", "a lot"), ("engine_cc", 50), ("make", "Unknown Make"), ("model", "Civic"), ("city", "Dubai"),
    ("fuel_type", "Water"), ("transmission", 5), ("color", "Invisible"),
])
def test_invalid_value(url, field, value):
    response = client.post(url, json=CAR | {field: value})
    assert response.status_code == 422
    assert list(response.json()["errors"]) == [field]


@pytest.mark.parametrize("body", ["", "{}", "[]", "not json"])
def test_empty_or_broken_body(body):
    response = client.post("/api/predict", content=body, headers={"Content-Type": "application/json"})
    assert response.status_code == 422
    assert response.json()["errors"]


def test_rare_luxury_uae_car_has_warnings():
    result = client.post("/api/predict", json=CAR | {"country": "UAE", "city": "Dubai", "make": "BMW", "model": "X7"}).json()
    assert result["confidence"] == "Very low"
    assert "Only 1 ad for BMW X7" in result["warnings"][0]


@pytest.mark.parametrize("field, value", [("city", "Sheikhupura"), ("color", "Orange")])
def test_rare_city_or_colour_has_a_warning(field, value):
    result = client.post("/api/predict", json=CAR | {field: value}).json()
    assert result["confidence"] == "Low"
    assert value in result["warnings"][0]


def test_cheap_car_range_is_never_negative():
    result = client.post("/api/predict", json=CAR | {"make": "Suzuki", "model": "Mehran", "year": 1995}).json()
    assert 0 < result["range_low_pkr"] <= result["price_pkr"]


def test_unexpected_error_is_hidden(monkeypatch):
    def broken(car):
        raise RuntimeError("secret detail")
    monkeypatch.setattr(model_service, "predict", broken)
    response = client.post("/api/predict", json=CAR)
    assert response.status_code == 500
    assert "secret" not in response.text


def test_options():
    options = client.get("/api/options").json()
    assert "Corolla" in options["models_by_make"]["Toyota"]
    assert set(options["models_by_make"]) == set(options["makes"])
    assert "Dubai" in options["cities_by_country"]["UAE"]
    assert options["min_year"] == 1984


def test_every_model_in_the_options_loses_value_each_year():
    # Every make/model in the dropdowns must work. The engine size is empty on purpose.
    for make, models in client.get("/api/options").json()["models_by_make"].items():
        for model in models:
            response = client.post("/api/depreciation", json=CAR | {"make": make, "model": model, "engine_cc": None})
            assert response.status_code == 200
            years = response.json()["years"]
            prices = [year["price_pkr"] for year in years]
            assert len(years) == 6 and years[0]["lost_pct"] == 0
            assert prices == sorted(prices, reverse=True), (make, model)


def test_insights():
    insights = client.get("/api/insights").json()
    assert insights["total_ads"] == sum(source["ads"] for source in insights["ads_per_source"]) == 288
    assert len(insights["price_by_make"]) == 10
    assert insights["tuning"]

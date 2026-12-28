"""Checks every input before it reaches the model (Pydantic)."""
from datetime import date

from pydantic import BaseModel, Field, field_validator

from . import model_service as service

MIN_YEAR = service.RANGES["year"][0]
MAX_MILEAGE = 1_000_000
MIN_ENGINE, MAX_ENGINE = 600, 8000


def must_be_known(value, known, label):
    if value not in known:
        raise ValueError(f"'{value[:40]}' is not a known {label}. Please choose one from the list.")
    return value


class CarInput(BaseModel):
    # Required fields. The order matters: model needs make, and city needs country.
    country: str
    make: str
    model: str
    year: int
    mileage_km: float = Field(ge=0, le=MAX_MILEAGE)
    fuel_type: str
    transmission: str
    # Optional fields: they may be missing or null.
    engine_cc: float | None = Field(default=None, ge=MIN_ENGINE, le=MAX_ENGINE)
    city: str | None = None
    color: str | None = None

    @field_validator("engine_cc", "city", "color", mode="before")
    @classmethod
    def empty_text_means_missing(cls, value):
        return None if value == "" else value

    @field_validator("country", "make", "fuel_type", "transmission", "color")
    @classmethod
    def check_known_value(cls, value, info):
        if value is None:
            return value
        return must_be_known(value, service.KNOWN[info.field_name], LABELS[info.field_name].lower())

    @field_validator("model")
    @classmethod
    def check_model(cls, value, info):
        make = info.data.get("make")  # missing if the make itself was wrong
        return must_be_known(value, service.MODELS_BY_MAKE[make], f"{make} model") if make else value

    @field_validator("city")
    @classmethod
    def check_city(cls, value, info):
        country = info.data.get("country")
        if value is None or country is None:
            return value
        return must_be_known(value, service.CITIES_BY_COUNTRY[country], f"city in {country}")

    @field_validator("year")
    @classmethod
    def check_year(cls, value):
        this_year = date.today().year
        if not MIN_YEAR <= value <= this_year:
            raise ValueError(f"Year must be between {MIN_YEAR} and {this_year}.")
        return value


LABELS = {"country": "Country", "make": "Make", "model": "Model", "year": "Year", "mileage_km": "Mileage",
          "fuel_type": "Fuel type", "transmission": "Transmission", "engine_cc": "Engine size", "city": "City",
          "color": "Colour"}


class Prediction(BaseModel):
    price_pkr: int
    price_lakh: float
    range_low_pkr: int
    range_high_pkr: int
    confidence: str
    warnings: list[str]
    notes: list[str]


class YearValue(BaseModel):
    years_from_now: int
    mileage_km: int
    price_pkr: int
    price_lakh: float
    lost_pct: float


class Depreciation(BaseModel):
    years: list[YearValue]
    confidence: str
    warnings: list[str]
    notes: list[str]


def input_limits():
    """The number limits, so that the frontend checks the same rules as the backend."""
    return {"min_year": MIN_YEAR, "max_year": date.today().year, "max_mileage_km": MAX_MILEAGE,
            "min_engine_cc": MIN_ENGINE, "max_engine_cc": MAX_ENGINE}


def friendly_errors(errors):
    """Turn Pydantic's technical errors into one short message for each wrong field."""
    messages = {}
    for error in errors:
        field = str(error["loc"][1]) if len(error["loc"]) > 1 else "body"
        label = LABELS.get(field)
        kind, limits = error["type"], error.get("ctx", {})
        if label is None:  # the whole body is empty or is not valid JSON
            messages["body"] = "Please send the car details as JSON."
        elif kind == "missing" or error.get("input") in (None, ""):
            messages[field] = f"{label} is required."
        elif kind == "value_error":  # our own messages from the validators above
            messages[field] = str(limits["error"])
        elif kind == "greater_than_equal":
            messages[field] = f"{label} must be at least {limits['ge']:,.0f}."
        elif kind == "less_than_equal":
            messages[field] = f"{label} must be at most {limits['le']:,.0f}."
        elif field in ("year", "mileage_km", "engine_cc"):
            messages[field] = f"{label} must be a {'whole ' if field == 'year' else ''}number."
        else:
            messages[field] = f"{label} is not valid."
    return messages

"""FastAPI backend of the Used Car Price Intelligence app.

Run from the backend folder:  uvicorn app.main:app --reload
Interactive API page:         http://127.0.0.1:8000/docs
"""
import logging
import os

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from . import model_service
from .insights import INSIGHTS
from .schemas import CarInput, Depreciation, Prediction, friendly_errors, input_limits

logger = logging.getLogger("uvicorn.error")

app = FastAPI(title="Used Car Price Intelligence API")


@app.middleware("http")
async def catch_unexpected_errors(request: Request, call_next):
    """Any unexpected error: write the details to the log, send only a simple message to the user."""
    try:
        return await call_next(request)
    except Exception:
        logger.exception("Unexpected error on %s", request.url.path)
        return JSONResponse(status_code=500, content={"message": "Something went wrong on the server. Please try again."})


# Added after the middleware above, so error answers also get the CORS headers.
# CORS: only these websites may call the API from a browser.
# On the server, ALLOWED_ORIGINS holds the public frontend URL (several are separated by commas).
LOCAL_ORIGINS = ["http://localhost:5173", "http://127.0.0.1:5173"]
extra_origins = [url.strip().rstrip("/") for url in os.getenv("ALLOWED_ORIGINS", "").split(",") if url.strip()]
app.add_middleware(CORSMiddleware, allow_origins=LOCAL_ORIGINS + extra_origins,
                   allow_methods=["GET", "POST"], allow_headers=["Content-Type"])


@app.exception_handler(RequestValidationError)
async def invalid_input(request: Request, error: RequestValidationError):
    """Wrong or missing input: HTTP 422 with one short message for each wrong field."""
    return JSONResponse(status_code=422, content={"message": "Please check the car details.",
                                                  "errors": friendly_errors(error.errors())})


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/predict", response_model=Prediction)
def predict(car: CarInput):
    return model_service.predict(car.model_dump())


@app.post("/api/depreciation", response_model=Depreciation)
def depreciation(car: CarInput):
    return model_service.depreciation(car.model_dump())


@app.get("/api/options")
def options():
    return {**model_service.options(), **input_limits()}


@app.get("/api/insights")
def insights():
    return INSIGHTS

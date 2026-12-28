"""FastAPI backend of the Used Car Price Intelligence app.

Run from the backend folder:  uvicorn app.main:app --reload
Interactive API page:         http://127.0.0.1:8000/docs
"""
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Used Car Price Intelligence API")

# CORS: only these websites may call the API from a browser.
# On the server, ALLOWED_ORIGINS holds the public frontend URL (several are separated by commas).
LOCAL_ORIGINS = ["http://localhost:5173", "http://127.0.0.1:5173"]
extra_origins = [url.strip().rstrip("/") for url in os.getenv("ALLOWED_ORIGINS", "").split(",") if url.strip()]
app.add_middleware(CORSMiddleware, allow_origins=LOCAL_ORIGINS + extra_origins,
                   allow_methods=["GET", "POST"], allow_headers=["Content-Type"])


@app.get("/api/health")
def health():
    return {"status": "ok"}

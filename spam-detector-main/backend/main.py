"""
Spam Detector — Backend API
FastAPI application with ML-powered spam/phishing/fraud detection.

Start with:
    uvicorn main:app --reload --port 8000
"""

import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routes import detection, threats, models, system, auth, features

# ── App ──
app = FastAPI(
    title="Spam Detector API",
    description="ML-powered spam, phishing, and fraud detection platform",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ── CORS ──
allowed_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routes ──
app.include_router(detection.router, prefix="/api/v1", tags=["Detection"])
app.include_router(threats.router, prefix="/api/v1", tags=["Threats"])
app.include_router(models.router, prefix="/api/v1", tags=["Models"])
app.include_router(system.router, prefix="/api/v1", tags=["System"])
app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])
app.include_router(features.router, prefix="/api/v1", tags=["Dashboard Features"])


@app.on_event("startup")
async def startup_event():
    """Initial setup on server start."""
    # Seed the store with initial history for the dashboard
    from services.store import DetectionStore
    store = DetectionStore.get_instance()
    store.seed_data()
    print("🚀 Spam Detector Backend initialized with seed data.")


@app.get("/")
async def root():
    return {
        "name": "Spam Detector API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/v1/health",
    }

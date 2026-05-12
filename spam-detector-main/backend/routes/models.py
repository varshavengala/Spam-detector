"""
Models API route — list available ML models.
"""

from fastapi import APIRouter
from schemas.detection import ModelInfo

router = APIRouter()

MODELS = [
    ModelInfo(
        id="phishnet-xl",
        name="PhishNet XL",
        version="v3.2.1",
        accuracy=96.8,
        status="Production",
        description="Primary phishing & spam detection model. TF-IDF + Logistic Regression with 4-class output.",
        last_trained="2026-03-20T10:00:00Z",
    ),
    ModelInfo(
        id="fraudguard",
        name="FraudGuard",
        version="v2.1.0",
        accuracy=94.2,
        status="Staging",
        description="Specialized financial fraud and scam detection model optimized for transactional text.",
        last_trained="2026-03-15T14:30:00Z",
    ),
    ModelInfo(
        id="urlscanner",
        name="URL Scanner",
        version="v1.5.3",
        accuracy=92.1,
        status="Production",
        description="Malicious URL detection using character-level features and domain reputation analysis.",
        last_trained="2026-03-18T09:00:00Z",
    ),
    ModelInfo(
        id="voiceshield",
        name="VoiceShield",
        version="v1.0.0-beta",
        accuracy=87.5,
        status="Beta",
        description="Voice scam detection using audio feature extraction and speech-to-text analysis.",
        last_trained="2026-03-10T16:00:00Z",
    ),
]


@router.get("/models", response_model=list[ModelInfo])
async def list_models():
    """List all available detection models."""
    return MODELS

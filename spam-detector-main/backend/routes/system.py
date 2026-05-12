"""
System routes — health check and reporting.
"""

import uuid
from fastapi import APIRouter

from schemas.detection import HealthResponse, ReportRequest, ReportResponse
from services.store import DetectionStore
from ml.predictor import SpamDetector

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """System health check with model status."""
    store = DetectionStore.get_instance()

    # Verify model status
    detector = SpamDetector.get_instance()
    model_active = detector.is_model_active

    return HealthResponse(
        status="healthy" if model_active else "degraded",
        model_loaded=model_active,
        model_version="phishnet-xl-v3.2.1",
        uptime_seconds=round(store.uptime_seconds, 1),
        total_detections=store.total_detections,
    )


@router.post("/report", response_model=ReportResponse)
async def submit_report(request: ReportRequest):
    """Submit a false positive/negative report for model improvement."""
    store = DetectionStore.get_instance()
    record = store.add_report(request.model_dump())

    return ReportResponse(
        id=record["id"],
        status="received",
        message=f"Report {record['id']} received. Thank you for improving our models.",
    )

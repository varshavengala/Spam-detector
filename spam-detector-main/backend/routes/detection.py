"""
Detection API routes — single and bulk text analysis.
"""

import time
import json
from fastapi import APIRouter, HTTPException, UploadFile, File, Form

from ml.predictor import SpamDetector
from schemas.detection import (
    DetectionRequest,
    DetectionResponse,
    BulkDetectionRequest,
    BulkDetectionResponse,
    TokenImportance,
    DetailField,
)
from services.store import DetectionStore

router = APIRouter()


def _format_response(result: dict) -> DetectionResponse:
    """Convert predictor output to Pydantic response."""
    return DetectionResponse(
        id=result["id"],
        prediction=result["prediction"],
        confidence=result["confidence"],
        risk_score=result["risk_score"],
        category=result["category"],
        tokens=[TokenImportance(**t) for t in result["tokens"]],
        details=[DetailField(**d) for d in result["details"]],
        model=result["model"],
        latency_ms=result["latency_ms"],
    )


@router.post("/detect", response_model=DetectionResponse, response_model_by_alias=True)
async def detect(request: DetectionRequest):
    """
    Unified detection endpoint using Pydantic validation.
    """
    try:
        detector = SpamDetector.get_instance()
        store = DetectionStore.get_instance()

        input_text = request.text
        analysis_mode = request.mode

        result = detector.predict(input_text, mode=analysis_mode)
        store.add_detection(result, input_text)
        return _format_response(result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/detect/file", response_model=DetectionResponse, response_model_by_alias=True)
async def detect_file(
    file: UploadFile = File(...),
    mode: str = Form("file")
):
    """
    Specialized endpoint for file uploads with text extraction.
    """
    try:
        detector = SpamDetector.get_instance()
        store = DetectionStore.get_instance()

        content = await file.read()
        filename = file.filename.lower()
        
        # Smart extraction for text-based formats
        try:
            if filename.endswith(".json"):
                data = json.loads(content)
                input_text = json.dumps(data, indent=2)
            elif filename.endswith(".csv"):
                try:
                    input_text = content.decode("utf-8")
                except UnicodeDecodeError:
                    input_text = f"Binary/Non-UTF8 CSV: {file.filename} ({len(content)} bytes)"
            elif filename.endswith(".txt") or filename.endswith(".md"):
                try:
                    input_text = content.decode("utf-8")
                except UnicodeDecodeError:
                    input_text = f"Binary/Non-UTF8 Text: {file.filename} ({len(content)} bytes)"
            else:
                input_text = f"Binary Analysis: {file.filename} ({len(content)} bytes)"
        except Exception:
            input_text = f"Raw File Data: {file.filename} ({len(content)} bytes)"

        result = detector.predict(input_text, mode=mode)
        store.add_detection(result, input_text)
        return _format_response(result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/bulk", response_model=BulkDetectionResponse, response_model_by_alias=True)
async def detect_bulk(request: BulkDetectionRequest):
    """
    Analyze multiple texts in batch using Pydantic validation.
    """
    try:
        detector = SpamDetector.get_instance()
        store = DetectionStore.get_instance()
        start_time = time.time()
        
        texts = request.texts
        # Limit to 100 for safety
        texts = [t for t in texts[:100] if t]
        
        results = []
        for t in texts:
            res = detector.predict(t)
            store.add_detection(res, t)
            results.append(_format_response(res))

        return BulkDetectionResponse(
            results=results,
            total=len(results),
            processing_time_ms=round((time.time() - start_time) * 1000),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/detect/bulk", response_model=BulkDetectionResponse, response_model_by_alias=True)
async def detect_bulk_alias(request: BulkDetectionRequest):
    """Alias for /bulk."""
    return await detect_bulk(request=request)


@router.post("/bulk/file", response_model=BulkDetectionResponse, response_model_by_alias=True)
async def detect_bulk_file(
    dataset: UploadFile = File(...)
):
    """
    Handle bulk analysis from uploaded CSV/JSON files.
    """
    try:
        detector = SpamDetector.get_instance()
        store = DetectionStore.get_instance()
        start_time = time.time()
        
        content = await dataset.read()
        filename = dataset.filename.lower()
        
        texts = []
        if filename.endswith(".json"):
            data = json.loads(content)
            if isinstance(data, list):
                texts = [str(x) for x in data]
            elif isinstance(data, dict) and "texts" in data:
                texts = [str(x) for x in data["texts"]]
        elif filename.endswith((".csv", ".txt", ".jsonl")):
            lines = content.decode("utf-8").splitlines()
            texts = [l.strip() for l in lines if l.strip()]
            
        # Limit to 100 for safety in this environment
        texts = texts[:100]
        
        results = []
        for t in texts:
            res = detector.predict(t)
            store.add_detection(res, t)
            results.append(_format_response(res))

        return BulkDetectionResponse(
            results=results,
            total=len(results),
            processing_time_ms=round((time.time() - start_time) * 1000),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

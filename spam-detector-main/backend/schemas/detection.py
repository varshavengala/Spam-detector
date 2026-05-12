"""
Pydantic models for API request/response schemas.
Matches the frontend's DetectionResult interface.
"""

from pydantic import BaseModel, Field
from typing import Optional


# ── Detection ──

class DetectionOptions(BaseModel):
    explainability: bool = True
    risk_scoring: bool = True


class DetectionRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=50000, description="Text to analyze")
    mode: str = Field(default="text", description="Detection mode: text, url, file, voice")
    models: list[str] = Field(default=["phishnet-xl"], description="Models to use")
    options: DetectionOptions = Field(default_factory=DetectionOptions)


class TokenImportance(BaseModel):
    text: str
    importance: float


class DetailField(BaseModel):
    label: str
    value: str


class DetectionResponse(BaseModel):
    model_config = {
        "populate_by_name": True,
        "from_attributes": True,
    }

    id: str
    prediction: str
    confidence: float
    risk_score: int = Field(..., serialization_alias="riskScore")
    category: str
    tokens: list[TokenImportance]
    details: list[DetailField]
    model: str
    latency_ms: int = Field(..., serialization_alias="latency_ms") # Frontend uses latency_ms, so this stays same but included for clarity


# ── Bulk Detection ──

class BulkDetectionRequest(BaseModel):
    texts: list[str] = Field(..., min_length=1, max_length=1000, description="Texts to analyze")


class BulkDetectionResponse(BaseModel):
    results: list[DetectionResponse]
    total: int
    processing_time_ms: int


# ── Threats ──

class ThreatRecord(BaseModel):
    id: str
    text_preview: str
    prediction: str
    confidence: float
    risk_score: int
    category: str
    timestamp: str
    source: str = "api"


# ── Models ──

class ModelInfo(BaseModel):
    id: str
    name: str
    version: str
    accuracy: float
    status: str
    description: str
    last_trained: str


# ── Reports ──

class ReportRequest(BaseModel):
    detection_id: str
    report_type: str = Field(..., description="false_positive or false_negative")
    correct_label: Optional[str] = None
    notes: Optional[str] = None


class ReportResponse(BaseModel):
    id: str
    status: str
    message: str


# ── Campaign ──

class CampaignRecord(BaseModel):
    id: str
    name: str
    type: str
    severity: str
    target_count: int
    first_seen: str
    last_seen: str
    status: str


# ── Health ──

class HealthResponse(BaseModel):
    status: str
    model_loaded: bool
    model_version: str
    uptime_seconds: float
    total_detections: int

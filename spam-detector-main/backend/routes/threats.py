"""
Threats and campaigns API routes.
"""

from fastapi import APIRouter, Query
from schemas.detection import ThreatRecord, CampaignRecord
from services.store import DetectionStore

router = APIRouter()


@router.get("/threats", response_model=list[ThreatRecord])
async def list_threats(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
):
    """List recent detection history."""
    store = DetectionStore.get_instance()
    detections = store.get_detections(limit=limit, offset=offset)
    return [ThreatRecord(**d) for d in detections]


# Static campaign data for the threat intelligence page
CAMPAIGNS = [
    CampaignRecord(
        id="camp_001",
        name="Operation DarkPhish",
        type="Credential Harvesting",
        severity="Critical",
        target_count=12450,
        first_seen="2026-01-15T08:00:00Z",
        last_seen="2026-03-25T12:00:00Z",
        status="Active",
    ),
    CampaignRecord(
        id="camp_002",
        name="GiftCard Scam Wave",
        type="Financial Fraud",
        severity="High",
        target_count=8320,
        first_seen="2026-02-01T14:00:00Z",
        last_seen="2026-03-24T09:30:00Z",
        status="Active",
    ),
    CampaignRecord(
        id="camp_003",
        name="FakeInvoice Blitz",
        type="Business Email Compromise",
        severity="High",
        target_count=5670,
        first_seen="2026-02-20T11:00:00Z",
        last_seen="2026-03-23T16:45:00Z",
        status="Monitoring",
    ),
    CampaignRecord(
        id="camp_004",
        name="CryptoDoubler 2026",
        type="Investment Scam",
        severity="Medium",
        target_count=3200,
        first_seen="2026-03-01T06:00:00Z",
        last_seen="2026-03-22T20:15:00Z",
        status="Monitoring",
    ),
    CampaignRecord(
        id="camp_005",
        name="SMS Toll Fraud Ring",
        type="Smishing",
        severity="Critical",
        target_count=18900,
        first_seen="2025-12-10T03:00:00Z",
        last_seen="2026-03-25T07:00:00Z",
        status="Active",
    ),
]


@router.get("/campaigns", response_model=list[CampaignRecord])
async def list_campaigns():
    """List active threat campaigns."""
    return CAMPAIGNS

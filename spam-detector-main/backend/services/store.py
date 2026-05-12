"""
In-memory store for detection history and reports.
Thread-safe, capped at 1000 entries.
"""

import time
import uuid
from collections import deque
from threading import Lock
from typing import Optional


class DetectionStore:
    """Thread-safe in-memory store for detections and reports."""

    _instance: Optional["DetectionStore"] = None

    def __init__(self):
        self._detections: deque = deque(maxlen=1000)
        self._reports: deque = deque(maxlen=500)
        self._lock = Lock()
        self._start_time = time.time()
        self._total_detections = 0

    @classmethod
    def get_instance(cls) -> "DetectionStore":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def add_detection(self, detection: dict, source_text: str) -> None:
        """Store a detection result."""
        with self._lock:
            self._total_detections += 1
            self._detections.appendleft({
                "id": detection["id"],
                "text_preview": source_text[:100] + ("..." if len(source_text) > 100 else ""),
                "prediction": detection["prediction"],
                "confidence": detection["confidence"],
                "risk_score": detection["risk_score"],
                "category": detection["category"],
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "source": "api",
            })

    def get_detections(self, limit: int = 50, offset: int = 0) -> list[dict]:
        """Get recent detections."""
        with self._lock:
            items = list(self._detections)
            return items[offset : offset + limit]

    def add_report(self, report: dict) -> dict:
        """Store a false positive/negative report."""
        with self._lock:
            record = {
                "id": f"rpt_{uuid.uuid4().hex[:8]}",
                "detection_id": report.get("detection_id"),
                "report_type": report.get("report_type"),
                "correct_label": report.get("correct_label"),
                "notes": report.get("notes"),
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "status": "received",
            }
            self._reports.appendleft(record)
            return record

    def seed_data(self) -> None:
        """Populate the store with initial sample data."""
        with self._lock:
            if len(self._detections) > 0:
                return

            samples = [
                ("Urgent: Your Amazon account has been suspended. Please login to verify.", "Phishing", 98.2, 95, "Credential Harvesting"),
                ("WINNER! You've been selected for a $500 Walmart Gift Card. Click here!", "Spam", 89.5, 65, "Promotional Scam"),
                ("Suspicious activity detected on your bank account. Review transaction #5021", "Fraud", 94.1, 88, "Financial Fraud"),
                ("Hey, are we still meeting for lunch at 12:30? Let me know.", "Legitimate", 95.8, 5, "Personal Message"),
                ("Your invoice #INV-2024-001 is ready for payment. View attachment.", "Fraud", 91.2, 82, "Business Email Compromise"),
            ]

            for i, (text, pred, conf, risk, cat) in enumerate(samples):
                self._total_detections += 1
                self._detections.append({
                    "id": f"TH-502{i}",
                    "text_preview": text,
                    "prediction": pred,
                    "confidence": conf,
                    "risk_score": risk,
                    "category": cat,
                    "timestamp": f"{1 + i*2} min ago", # Frontend expects "X min ago" in some places or ISO
                    "source": "api",
                })

    @property
    def total_detections(self) -> int:
        return self._total_detections

    @property
    def uptime_seconds(self) -> float:
        return time.time() - self._start_time

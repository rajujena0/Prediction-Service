import numpy as np
from datetime import datetime
from typing import List, Optional
from app.models import LogEvent, Alert, MetricsSummary
from app.config import settings


class MonitoringService:
    def __init__(self):
        self.events: list[dict] = []

    # ── Ingestion ─────────────────────────────────────────────────────────────

    def record(self, event: LogEvent):
        entry = event.dict()
        entry["timestamp"] = datetime.utcnow().isoformat()
        self.events.append(entry)

    # ── Aggregation ───────────────────────────────────────────────────────────

    def summarize(self, model_id: Optional[str] = None) -> MetricsSummary:
        events = self.events
        if model_id:
            events = [e for e in events if e.get("model_id") == model_id]

        predictions = [e for e in events if e.get("event") == "prediction"]
        errors = [e for e in events if e.get("event") == "error" or e.get("error")]

        latencies = [
            e["latency_ms"] for e in predictions if e.get("latency_ms") is not None
        ]

        avg_latency = round(float(np.mean(latencies)), 2) if latencies else None
        p95_latency = round(float(np.percentile(latencies, 95)), 2) if latencies else None
        p99_latency = round(float(np.percentile(latencies, 99)), 2) if latencies else None

        total = len(predictions)
        error_count = len(errors)
        error_rate = round(error_count / total, 4) if total > 0 else 0.0

        models_tracked = list({e["model_id"] for e in events if e.get("model_id")})

        return MetricsSummary(
            total_predictions=total,
            avg_latency_ms=avg_latency,
            p95_latency_ms=p95_latency,
            p99_latency_ms=p99_latency,
            error_count=error_count,
            error_rate=error_rate,
            models_tracked=models_tracked,
        )

    # ── Alerting ──────────────────────────────────────────────────────────────

    def check_alerts(self) -> List[Alert]:
        alerts: List[Alert] = []
        summary = self.summarize()

        # High error rate
        if summary.error_rate > settings.ALERT_ERROR_RATE_THRESHOLD:
            alerts.append(Alert(
                level="critical",
                message=f"Error rate {summary.error_rate:.1%} exceeds threshold "
                        f"{settings.ALERT_ERROR_RATE_THRESHOLD:.1%}",
                metric="error_rate",
                value=summary.error_rate,
                threshold=settings.ALERT_ERROR_RATE_THRESHOLD,
            ))

        # High latency
        if summary.p95_latency_ms and summary.p95_latency_ms > settings.ALERT_LATENCY_MS_THRESHOLD:
            alerts.append(Alert(
                level="warning",
                message=f"P95 latency {summary.p95_latency_ms}ms exceeds threshold "
                        f"{settings.ALERT_LATENCY_MS_THRESHOLD}ms",
                metric="p95_latency_ms",
                value=summary.p95_latency_ms,
                threshold=settings.ALERT_LATENCY_MS_THRESHOLD,
            ))

        # No recent predictions (possible service outage)
        recent = [
            e for e in self.events[-50:]
            if e.get("event") == "prediction"
        ]
        if summary.total_predictions > 10 and len(recent) == 0:
            alerts.append(Alert(
                level="warning",
                message="No predictions recorded in the last 50 events — possible outage.",
                metric="recent_predictions",
                value=0,
            ))

        return alerts

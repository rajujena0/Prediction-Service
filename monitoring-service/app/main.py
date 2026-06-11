from fastapi import FastAPI, HTTPException, Query
from app.models import LogEvent, Alert, MetricsSummary
from app.services import MonitoringService

app = FastAPI(title="Monitoring Service", version="1.0.0")
monitoring = MonitoringService()


@app.get("/health")
async def health():
    return {"status": "ok", "service": "monitoring-service",
            "total_events": len(monitoring.events)}


@app.post("/log")
async def log_event(event: LogEvent):
    monitoring.record(event)
    return {"message": "logged"}


@app.get("/metrics", response_model=MetricsSummary)
async def get_metrics(model_id: str = None):
    return monitoring.summarize(model_id=model_id)


@app.get("/events")
async def list_events(
    model_id: str = None,
    event_type: str = None,
    limit: int = Query(default=100, le=1000),
):
    results = monitoring.events
    if model_id:
        results = [e for e in results if e.get("model_id") == model_id]
    if event_type:
        results = [e for e in results if e.get("event") == event_type]
    return results[-limit:]


@app.get("/alerts", response_model=list[Alert])
async def get_alerts():
    return monitoring.check_alerts()


@app.delete("/events")
async def clear_events():
    monitoring.events.clear()
    return {"message": "All events cleared"}

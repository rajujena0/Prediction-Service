import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

PRED_EVENT = {
    "event": "prediction",
    "model_id": "default",
    "latency_ms": 42.5,
    "input_size": 4,
}


def test_health():
    r = client.get("/health")
    assert r.status_code == 200


def test_log_event():
    r = client.post("/log", json=PRED_EVENT)
    assert r.status_code == 200


def test_metrics_after_logging():
    for _ in range(5):
        client.post("/log", json=PRED_EVENT)

    r = client.get("/metrics")
    assert r.status_code == 200
    data = r.json()
    assert data["total_predictions"] >= 5
    assert data["avg_latency_ms"] is not None


def test_metrics_filter_by_model():
    client.post("/log", json={**PRED_EVENT, "model_id": "special-model"})
    r = client.get("/metrics?model_id=special-model")
    assert r.status_code == 200
    assert "special-model" in r.json()["models_tracked"]


def test_list_events():
    r = client.get("/events")
    assert r.status_code == 200
    assert isinstance(r.json(), list)


def test_alerts_no_issues():
    r = client.get("/alerts")
    assert r.status_code == 200
    assert isinstance(r.json(), list)


def test_high_error_rate_triggers_alert():
    client.delete("/events")
    # Log 90 errors out of 100 events → 90% error rate
    for _ in range(90):
        client.post("/log", json={"event": "error", "model_id": "bad-model", "error": "crash"})
    for _ in range(10):
        client.post("/log", json={**PRED_EVENT, "model_id": "bad-model"})

    r = client.get("/alerts")
    alerts = r.json()
    assert any(a["level"] == "critical" for a in alerts)

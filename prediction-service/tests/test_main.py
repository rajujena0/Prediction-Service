import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_predict_default_model():
    r = client.post("/predict", json={"model_id": "default", "features": [0.1, 0.2, 0.3, 0.4]})
    assert r.status_code == 200
    data = r.json()
    assert "prediction" in data
    assert "latency_ms" in data


def test_predict_unknown_model():
    r = client.post("/predict", json={"model_id": "ghost", "features": [1, 2, 3, 4]})
    assert r.status_code == 404


def test_predict_missing_features():
    r = client.post("/predict", json={"model_id": "default"})
    assert r.status_code == 422

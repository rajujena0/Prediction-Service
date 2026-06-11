import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200


def test_start_training_job():
    r = client.post("/train", json={
        "model_name": "test-model",
        "dataset_path": "/data/test.csv",
        "algorithm": "random_forest",
        "hyperparameters": {"n_estimators": 5},
    })
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "pending"
    assert "job_id" in data


def test_list_jobs():
    r = client.get("/jobs")
    assert r.status_code == 200
    assert isinstance(r.json(), list)


def test_get_job_not_found():
    r = client.get("/jobs/nonexistent")
    assert r.status_code == 404

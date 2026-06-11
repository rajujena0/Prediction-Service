from fastapi.testclient import TestClient
from unittest.mock import patch, AsyncMock
from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_predict_no_token():
    response = client.post("/predict", json={"features": [1, 2, 3]})
    assert response.status_code == 401


def test_train_no_token():
    response = client.post("/train", json={"model_name": "test", "dataset_path": "/data"})
    assert response.status_code == 401


def test_list_models_no_token():
    response = client.get("/models")
    assert response.status_code == 401

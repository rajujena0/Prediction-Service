from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

MODEL_PAYLOAD = {
    "name": "my-model",
    "algorithm": "random_forest",
    "metrics": {"accuracy": 0.95},
    "size_bytes": 1024,
}


def test_health():
    r = client.get("/health")
    assert r.status_code == 200


def test_register_model():
    r = client.post("/models", json=MODEL_PAYLOAD)
    assert r.status_code == 200
    data = r.json()
    assert data["name"] == "my-model"
    assert data["version"] == 1
    assert data["stage"] == "staging"


def test_list_models():
    r = client.get("/models")
    assert r.status_code == 200
    assert isinstance(r.json(), list)


def test_get_model():
    r = client.post("/models", json=MODEL_PAYLOAD)
    model_id = r.json()["id"]

    r2 = client.get(f"/models/{model_id}")
    assert r2.status_code == 200
    assert r2.json()["id"] == model_id


def test_promote_model():
    r = client.post("/models", json=MODEL_PAYLOAD)
    model_id = r.json()["id"]

    r2 = client.put(f"/models/{model_id}/promote?stage=production")
    assert r2.status_code == 200

    r3 = client.get(f"/models/{model_id}")
    assert r3.json()["stage"] == "production"


def test_versioning():
    for _ in range(3):
        client.post("/models", json=MODEL_PAYLOAD)
    r = client.get("/models?name=my-model")
    versions = [m["version"] for m in r.json() if m["name"] == "my-model"]
    assert len(set(versions)) == len(versions)  # all unique versions

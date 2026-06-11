import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200


def test_register_and_login():
    payload = {"email": "test@example.com", "password": "secret123"}
    r = client.post("/register", json=payload)
    assert r.status_code == 200
    assert "id" in r.json()

    r2 = client.post("/login", json=payload)
    assert r2.status_code == 200
    assert "access_token" in r2.json()


def test_login_invalid_credentials():
    r = client.post("/login", json={"email": "no@no.com", "password": "wrong"})
    assert r.status_code == 401


def test_get_user_not_found():
    r = client.get("/users/nonexistent-id")
    assert r.status_code == 404

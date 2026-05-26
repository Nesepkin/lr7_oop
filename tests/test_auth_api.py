from fastapi.testclient import TestClient

from tests._app_factory import build_test_app


def _client() -> TestClient:
    return TestClient(build_test_app())


def test_register_returns_token_and_user():
    client = _client()
    resp = client.post("/auth/register", json={"email": "a@b.com", "password": "strongpw"})
    assert resp.status_code == 201, resp.text
    body = resp.json()
    assert body["data"]["token_type"] == "bearer"
    assert body["data"]["user"]["email"] == "a@b.com"
    assert body["data"]["access_token"]


def test_register_duplicate_email_returns_409():
    client = _client()
    client.post("/auth/register", json={"email": "a@b.com", "password": "strongpw"})
    resp = client.post("/auth/register", json={"email": "a@b.com", "password": "strongpw"})
    assert resp.status_code == 409


def test_login_with_correct_credentials_returns_token():
    client = _client()
    client.post("/auth/register", json={"email": "a@b.com", "password": "strongpw"})
    resp = client.post("/auth/login", json={"email": "a@b.com", "password": "strongpw"})
    assert resp.status_code == 200
    assert resp.json()["data"]["access_token"]


def test_login_with_wrong_password_returns_401():
    client = _client()
    client.post("/auth/register", json={"email": "a@b.com", "password": "strongpw"})
    resp = client.post("/auth/login", json={"email": "a@b.com", "password": "nope"})
    assert resp.status_code == 401


def test_me_requires_token():
    client = _client()
    resp = client.get("/auth/me")
    assert resp.status_code == 401


def test_me_returns_authenticated_profile():
    client = _client()
    reg = client.post("/auth/register", json={"email": "a@b.com", "password": "strongpw"}).json()
    token = reg["data"]["access_token"]
    resp = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    assert resp.json()["data"]["email"] == "a@b.com"

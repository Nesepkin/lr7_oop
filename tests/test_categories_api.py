from fastapi.testclient import TestClient

from tests._app_factory import build_test_app


def _client_with_token() -> tuple[TestClient, dict[str, str]]:
    client = TestClient(build_test_app())
    reg = client.post("/auth/register", json={"email": "u@b.com", "password": "strongpw"}).json()
    headers = {"Authorization": f"Bearer {reg['data']['access_token']}"}
    return client, headers


def test_create_expense_and_income_categories_with_same_name():
    client, headers = _client_with_token()
    r1 = client.post("/categories", headers=headers, json={"name": "Bonus", "kind": "expense"})
    r2 = client.post("/categories", headers=headers, json={"name": "Bonus", "kind": "income"})
    assert r1.status_code == 201
    assert r2.status_code == 201, "(name, kind) is the uniqueness key, not name alone"


def test_duplicate_category_same_kind_returns_409():
    client, headers = _client_with_token()
    client.post("/categories", headers=headers, json={"name": "Food", "kind": "expense"})
    resp = client.post("/categories", headers=headers, json={"name": "Food", "kind": "expense"})
    assert resp.status_code == 409


def test_list_categories_returns_user_scoped():
    client, headers = _client_with_token()
    client.post("/categories", headers=headers, json={"name": "Food", "kind": "expense"})
    client.post("/categories", headers=headers, json={"name": "Salary", "kind": "income"})
    data = client.get("/categories", headers=headers).json()["data"]
    assert sorted(c["name"] for c in data) == ["Food", "Salary"]


def test_rename_category():
    client, headers = _client_with_token()
    created = client.post("/categories", headers=headers, json={"name": "Food", "kind": "expense"}).json()["data"]
    resp = client.patch(f"/categories/{created['id']}", headers=headers, json={"name": "Groceries"})
    assert resp.status_code == 200
    assert resp.json()["data"]["name"] == "Groceries"


def test_delete_category():
    client, headers = _client_with_token()
    created = client.post("/categories", headers=headers, json={"name": "Food", "kind": "expense"}).json()["data"]
    assert client.delete(f"/categories/{created['id']}", headers=headers).status_code == 200
    assert client.get("/categories", headers=headers).json()["data"] == []


def test_categories_require_authentication():
    client = TestClient(build_test_app())
    assert client.get("/categories").status_code == 401

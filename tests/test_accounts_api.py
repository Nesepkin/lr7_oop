from fastapi.testclient import TestClient

from tests._app_factory import build_test_app


def _client_with_token() -> tuple[TestClient, dict[str, str]]:
    client = TestClient(build_test_app())
    reg = client.post("/auth/register", json={"email": "u@b.com", "password": "strongpw"}).json()
    headers = {"Authorization": f"Bearer {reg['data']['access_token']}"}
    return client, headers


def test_list_accounts_empty_initially():
    client, headers = _client_with_token()
    resp = client.get("/accounts", headers=headers)
    assert resp.status_code == 200
    assert resp.json()["data"] == []


def test_create_account_and_list_it_back():
    client, headers = _client_with_token()
    resp = client.post("/accounts", headers=headers, json={"name": "Wallet", "kind": "cash", "balance": 50})
    assert resp.status_code == 201
    body = resp.json()["data"]
    assert body["name"] == "Wallet"
    assert body["balance"] == 50

    listed = client.get("/accounts", headers=headers).json()["data"]
    assert len(listed) == 1
    assert listed[0]["name"] == "Wallet"


def test_create_duplicate_account_name_returns_409():
    client, headers = _client_with_token()
    client.post("/accounts", headers=headers, json={"name": "Wallet"})
    resp = client.post("/accounts", headers=headers, json={"name": "Wallet"})
    assert resp.status_code == 409


def test_update_account_balance():
    client, headers = _client_with_token()
    created = client.post("/accounts", headers=headers, json={"name": "Wallet"}).json()["data"]
    resp = client.patch(f"/accounts/{created['id']}", headers=headers, json={"balance": 100})
    assert resp.status_code == 200
    assert resp.json()["data"]["balance"] == 100


def test_update_unknown_account_returns_404():
    client, headers = _client_with_token()
    resp = client.patch("/accounts/999", headers=headers, json={"balance": 1})
    assert resp.status_code == 404


def test_delete_account_removes_it():
    client, headers = _client_with_token()
    created = client.post("/accounts", headers=headers, json={"name": "Wallet"}).json()["data"]
    resp = client.delete(f"/accounts/{created['id']}", headers=headers)
    assert resp.status_code == 200
    assert client.get("/accounts", headers=headers).json()["data"] == []


def test_accounts_require_authentication():
    client = TestClient(build_test_app())
    assert client.get("/accounts").status_code == 401


def test_accounts_isolated_per_user():
    client = TestClient(build_test_app())
    a = client.post("/auth/register", json={"email": "a@b.com", "password": "strongpw"}).json()
    b = client.post("/auth/register", json={"email": "c@d.com", "password": "strongpw"}).json()
    ha = {"Authorization": f"Bearer {a['data']['access_token']}"}
    hb = {"Authorization": f"Bearer {b['data']['access_token']}"}

    client.post("/accounts", headers=ha, json={"name": "A-wallet"})
    client.post("/accounts", headers=hb, json={"name": "B-wallet"})

    assert [acc["name"] for acc in client.get("/accounts", headers=ha).json()["data"]] == ["A-wallet"]
    assert [acc["name"] for acc in client.get("/accounts", headers=hb).json()["data"]] == ["B-wallet"]

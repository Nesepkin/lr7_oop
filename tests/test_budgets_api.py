from fastapi.testclient import TestClient

from tests._app_factory import build_test_app


def _setup() -> tuple[TestClient, dict[str, str], int, int]:
    client = TestClient(build_test_app())
    reg = client.post("/auth/register", json={"email": "u@b.com", "password": "strongpw"}).json()
    headers = {"Authorization": f"Bearer {reg['data']['access_token']}"}
    account = client.post("/accounts", headers=headers, json={"name": "Wallet", "balance": 100}).json()["data"]
    food = client.post("/categories", headers=headers, json={"name": "Food", "kind": "expense"}).json()["data"]
    return client, headers, account["id"], food["id"]


def test_upsert_budget_creates_then_updates():
    client, headers, _, food_id = _setup()
    r1 = client.put(
        "/budgets",
        headers=headers,
        json={"category_id": food_id, "year": 2026, "month": 5, "limit_amount": 200},
    )
    assert r1.status_code == 200
    assert r1.json()["data"]["limit_amount"] == 200

    r2 = client.put(
        "/budgets",
        headers=headers,
        json={"category_id": food_id, "year": 2026, "month": 5, "limit_amount": 350},
    )
    assert r2.status_code == 200
    assert r2.json()["data"]["limit_amount"] == 350
    assert r2.json()["data"]["id"] == r1.json()["data"]["id"]


def test_budget_for_unknown_category_returns_404():
    client, headers, _, _ = _setup()
    resp = client.put(
        "/budgets",
        headers=headers,
        json={"category_id": 999, "year": 2026, "month": 5, "limit_amount": 100},
    )
    assert resp.status_code == 404


def test_budget_warning_emitted_when_expense_exceeds_limit():
    client, headers, account_id, food_id = _setup()
    from datetime import datetime, timezone

    now = datetime.now(tz=timezone.utc)
    client.put(
        "/budgets",
        headers=headers,
        json={"category_id": food_id, "year": now.year, "month": now.month, "limit_amount": 30},
    )

    resp = client.post(
        "/transactions",
        headers=headers,
        json={"account_id": account_id, "category_id": food_id, "amount": 50},
    )
    assert resp.status_code == 201
    body = resp.json()["data"]
    assert body["budget_warning"] is not None
    assert "exceeded" in body["budget_warning"].lower()


def test_no_warning_when_expense_within_limit():
    client, headers, account_id, food_id = _setup()
    from datetime import datetime, timezone

    now = datetime.now(tz=timezone.utc)
    client.put(
        "/budgets",
        headers=headers,
        json={"category_id": food_id, "year": now.year, "month": now.month, "limit_amount": 100},
    )

    resp = client.post(
        "/transactions",
        headers=headers,
        json={"account_id": account_id, "category_id": food_id, "amount": 20},
    )
    assert resp.json()["data"]["budget_warning"] is None


def test_delete_budget():
    client, headers, _, food_id = _setup()
    created = client.put(
        "/budgets",
        headers=headers,
        json={"category_id": food_id, "year": 2026, "month": 5, "limit_amount": 200},
    ).json()["data"]
    assert client.delete(f"/budgets/{created['id']}", headers=headers).status_code == 200
    assert client.get("/budgets", headers=headers).json()["data"] == []

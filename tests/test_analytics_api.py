from datetime import datetime, timezone

from fastapi.testclient import TestClient

from tests._app_factory import build_test_app


def _setup():
    client = TestClient(build_test_app())
    reg = client.post("/auth/register", json={"email": "u@b.com", "password": "strongpw"}).json()
    headers = {"Authorization": f"Bearer {reg['data']['access_token']}"}
    account = client.post("/accounts", headers=headers, json={"name": "Wallet", "balance": 0}).json()["data"]
    food = client.post("/categories", headers=headers, json={"name": "Food", "kind": "expense"}).json()["data"]
    transport = client.post("/categories", headers=headers, json={"name": "Transport", "kind": "expense"}).json()["data"]
    salary = client.post("/categories", headers=headers, json={"name": "Salary", "kind": "income"}).json()["data"]
    return client, headers, account["id"], food["id"], transport["id"], salary["id"]


def _iso(year: int, month: int, day: int) -> str:
    return datetime(year, month, day, tzinfo=timezone.utc).isoformat()


def test_summary_aggregates_per_category_within_period():
    client, headers, account_id, food_id, transport_id, salary_id = _setup()
    client.post("/transactions", headers=headers, json={
        "account_id": account_id, "category_id": food_id, "amount": 10, "happened_at": _iso(2026, 5, 10),
    })
    client.post("/transactions", headers=headers, json={
        "account_id": account_id, "category_id": food_id, "amount": 25, "happened_at": _iso(2026, 5, 15),
    })
    client.post("/transactions", headers=headers, json={
        "account_id": account_id, "category_id": transport_id, "amount": 7, "happened_at": _iso(2026, 5, 12),
    })
    client.post("/transactions", headers=headers, json={
        "account_id": account_id, "category_id": salary_id, "amount": 1000, "happened_at": _iso(2026, 5, 1),
    })
    # outside the window:
    client.post("/transactions", headers=headers, json={
        "account_id": account_id, "category_id": food_id, "amount": 999, "happened_at": _iso(2026, 6, 1),
    })

    resp = client.get(
        "/analytics/summary",
        headers=headers,
        params={"period_start": _iso(2026, 5, 1), "period_end": _iso(2026, 6, 1)},
    )
    assert resp.status_code == 200
    body = resp.json()["data"]
    by_name = {item["category_name"]: item["total"] for item in body["items"]}
    assert by_name == {"Food": 35.0, "Transport": 7.0, "Salary": 1000.0}
    assert body["total_expense"] == 42.0
    assert body["total_income"] == 1000.0


def test_summary_validates_period_order():
    client, headers, *_ = _setup()
    resp = client.get(
        "/analytics/summary",
        headers=headers,
        params={"period_start": _iso(2026, 6, 1), "period_end": _iso(2026, 5, 1)},
    )
    assert resp.status_code == 400


def test_summary_empty_when_no_transactions():
    client, headers, *_ = _setup()
    resp = client.get(
        "/analytics/summary",
        headers=headers,
        params={"period_start": _iso(2026, 5, 1), "period_end": _iso(2026, 6, 1)},
    )
    body = resp.json()["data"]
    assert body["items"] == []
    assert body["total_income"] == 0
    assert body["total_expense"] == 0


def test_summary_requires_authentication():
    client = TestClient(build_test_app())
    resp = client.get(
        "/analytics/summary",
        params={"period_start": _iso(2026, 5, 1), "period_end": _iso(2026, 6, 1)},
    )
    assert resp.status_code == 401

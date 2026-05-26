from fastapi.testclient import TestClient

from tests._app_factory import build_test_app


def _setup() -> tuple[TestClient, dict[str, str], int, int, int]:
    client = TestClient(build_test_app())
    reg = client.post("/auth/register", json={"email": "u@b.com", "password": "strongpw"}).json()
    headers = {"Authorization": f"Bearer {reg['data']['access_token']}"}
    account = client.post("/accounts", headers=headers, json={"name": "Wallet", "balance": 100}).json()["data"]
    food = client.post("/categories", headers=headers, json={"name": "Food", "kind": "expense"}).json()["data"]
    salary = client.post("/categories", headers=headers, json={"name": "Salary", "kind": "income"}).json()["data"]
    return client, headers, account["id"], food["id"], salary["id"]


def test_expense_decreases_account_balance():
    client, headers, account_id, food_id, _ = _setup()
    resp = client.post(
        "/transactions",
        headers=headers,
        json={"account_id": account_id, "category_id": food_id, "amount": 25},
    )
    assert resp.status_code == 201
    accounts = client.get("/accounts", headers=headers).json()["data"]
    assert accounts[0]["balance"] == 75


def test_income_increases_account_balance():
    client, headers, account_id, _, salary_id = _setup()
    client.post(
        "/transactions",
        headers=headers,
        json={"account_id": account_id, "category_id": salary_id, "amount": 200},
    )
    accounts = client.get("/accounts", headers=headers).json()["data"]
    assert accounts[0]["balance"] == 300


def test_unknown_account_returns_404():
    client, headers, _, food_id, _ = _setup()
    resp = client.post(
        "/transactions",
        headers=headers,
        json={"account_id": 999, "category_id": food_id, "amount": 10},
    )
    assert resp.status_code == 404


def test_unknown_category_returns_404():
    client, headers, account_id, _, _ = _setup()
    resp = client.post(
        "/transactions",
        headers=headers,
        json={"account_id": account_id, "category_id": 999, "amount": 10},
    )
    assert resp.status_code == 404


def test_list_transactions_filtered_by_category():
    client, headers, account_id, food_id, salary_id = _setup()
    client.post("/transactions", headers=headers, json={"account_id": account_id, "category_id": food_id, "amount": 10})
    client.post("/transactions", headers=headers, json={"account_id": account_id, "category_id": salary_id, "amount": 50})

    food_only = client.get(f"/transactions?category_id={food_id}", headers=headers).json()["data"]
    assert len(food_only) == 1
    assert food_only[0]["category_id"] == food_id


def test_negative_amount_rejected_by_validation():
    client, headers, account_id, food_id, _ = _setup()
    resp = client.post(
        "/transactions",
        headers=headers,
        json={"account_id": account_id, "category_id": food_id, "amount": -5},
    )
    assert resp.status_code == 422

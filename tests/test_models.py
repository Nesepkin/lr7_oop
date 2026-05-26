import pytest
from pydantic import ValidationError as PydanticValidationError

from domain.entities import TransactionKind
from presentation.schemas import (
    AccountCreate,
    BudgetUpsert,
    CategoryCreate,
    TransactionCreate,
    UserCreate,
)


def test_user_create_validates_email_and_password_length():
    user = UserCreate(email="a@b.com", password="strongpw")
    assert user.email == "a@b.com"

    with pytest.raises(PydanticValidationError):
        UserCreate(email="not-an-email", password="strongpw")

    with pytest.raises(PydanticValidationError):
        UserCreate(email="a@b.com", password="123")


def test_account_create_defaults():
    acc = AccountCreate(name="Main")
    assert acc.kind == "card"
    assert acc.balance == 0.0


def test_category_create_requires_kind_enum():
    cat = CategoryCreate(name="Food", kind=TransactionKind.EXPENSE)
    assert cat.kind is TransactionKind.EXPENSE

    with pytest.raises(PydanticValidationError):
        CategoryCreate(name="Food", kind="weird")  # type: ignore[arg-type]


def test_transaction_amount_must_be_positive():
    with pytest.raises(PydanticValidationError):
        TransactionCreate(account_id=1, category_id=1, amount=0)
    with pytest.raises(PydanticValidationError):
        TransactionCreate(account_id=1, category_id=1, amount=-5)
    ok = TransactionCreate(account_id=1, category_id=1, amount=10.5)
    assert ok.amount == 10.5


def test_budget_upsert_bounds():
    BudgetUpsert(category_id=1, year=2026, month=1, limit_amount=100)
    with pytest.raises(PydanticValidationError):
        BudgetUpsert(category_id=1, year=2026, month=13, limit_amount=100)
    with pytest.raises(PydanticValidationError):
        BudgetUpsert(category_id=1, year=2026, month=5, limit_amount=0)

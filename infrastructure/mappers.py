from domain.entities import Account, Budget, Category, Transaction, User
from infrastructure.orm import (
    AccountModel,
    BudgetModel,
    CategoryModel,
    TransactionModel,
    UserModel,
)


def user_to_domain(m: UserModel) -> User:
    return User(
        id=m.id,
        email=m.email,
        password_hash=m.password_hash,
        created_at=m.created_at,
    )


def account_to_domain(m: AccountModel) -> Account:
    return Account(
        id=m.id,
        user_id=m.user_id,
        name=m.name,
        kind=m.kind,
        balance=m.balance,
        created_at=m.created_at,
    )


def category_to_domain(m: CategoryModel) -> Category:
    return Category(
        id=m.id,
        user_id=m.user_id,
        name=m.name,
        kind=m.kind,
    )


def transaction_to_domain(m: TransactionModel) -> Transaction:
    return Transaction(
        id=m.id,
        account_id=m.account_id,
        category_id=m.category_id,
        amount=m.amount,
        kind=m.kind,
        note=m.note,
        happened_at=m.happened_at,
    )


def budget_to_domain(m: BudgetModel) -> Budget:
    return Budget(
        id=m.id,
        user_id=m.user_id,
        category_id=m.category_id,
        year=m.year,
        month=m.month,
        limit_amount=m.limit_amount,
    )

import enum
from dataclasses import dataclass
from datetime import datetime


class TransactionKind(str, enum.Enum):
    INCOME = "income"
    EXPENSE = "expense"


@dataclass
class User:
    id: int | None
    email: str
    password_hash: str
    created_at: datetime


@dataclass
class Account:
    id: int | None
    user_id: int
    name: str
    kind: str
    balance: float
    created_at: datetime


@dataclass
class Category:
    id: int | None
    user_id: int
    name: str
    kind: TransactionKind


@dataclass
class Transaction:
    id: int | None
    account_id: int
    category_id: int
    amount: float
    kind: TransactionKind
    note: str | None
    happened_at: datetime


@dataclass
class Budget:
    id: int | None
    user_id: int
    category_id: int
    year: int
    month: int
    limit_amount: float


@dataclass
class CategoryTotal:
    category_id: int
    category_name: str
    kind: TransactionKind
    total: float

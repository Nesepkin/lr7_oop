from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from domain.entities import TransactionKind


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    created_at: datetime


class TokenResponse(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    user: UserRead


class AccountCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    kind: Literal["cash", "card", "bank", "other"] = "card"
    balance: float = 0.0


class AccountUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    balance: float | None = None


class AccountRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    kind: str
    balance: float
    created_at: datetime


class CategoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    kind: TransactionKind


class CategoryUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)


class CategoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    kind: TransactionKind


class TransactionCreate(BaseModel):
    account_id: int
    category_id: int
    amount: float = Field(gt=0)
    note: str | None = Field(default=None, max_length=500)
    happened_at: datetime | None = None


class TransactionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    account_id: int
    category_id: int
    amount: float
    kind: TransactionKind
    note: str | None
    happened_at: datetime


class TransactionCreatedRead(BaseModel):
    transaction: TransactionRead
    budget_warning: str | None = None


class BudgetUpsert(BaseModel):
    category_id: int
    year: int = Field(ge=1970, le=9999)
    month: int = Field(ge=1, le=12)
    limit_amount: float = Field(gt=0)


class BudgetRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    category_id: int
    year: int
    month: int
    limit_amount: float


class SummaryItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    category_id: int
    category_name: str
    kind: TransactionKind
    total: float


class PeriodSummaryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    period_start: datetime
    period_end: datetime
    total_income: float
    total_expense: float
    items: list[SummaryItemRead]

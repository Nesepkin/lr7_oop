from datetime import datetime

from sqlalchemy import and_, func, select
from sqlalchemy.orm import Session

from domain.entities import (
    Account,
    Budget,
    Category,
    CategoryTotal,
    Transaction,
    TransactionKind,
    User,
)
from infrastructure.mappers import (
    account_to_domain,
    budget_to_domain,
    category_to_domain,
    transaction_to_domain,
    user_to_domain,
)
from infrastructure.orm import (
    AccountModel,
    BudgetModel,
    CategoryModel,
    TransactionModel,
    UserModel,
)


class SqlAlchemyUserRepository:
    def __init__(self, session: Session):
        self._session = session

    def get_by_id(self, user_id: int) -> User | None:
        m = self._session.get(UserModel, user_id)
        return user_to_domain(m) if m else None

    def get_by_email(self, email: str) -> User | None:
        stmt = select(UserModel).where(UserModel.email == email)
        m = self._session.execute(stmt).scalar_one_or_none()
        return user_to_domain(m) if m else None

    def add(self, user: User) -> User:
        m = UserModel(
            email=user.email,
            password_hash=user.password_hash,
            created_at=user.created_at,
        )
        self._session.add(m)
        self._session.commit()
        self._session.refresh(m)
        return user_to_domain(m)


class SqlAlchemyAccountRepository:
    def __init__(self, session: Session):
        self._session = session

    def list_for_user(self, user_id: int) -> list[Account]:
        stmt = select(AccountModel).where(AccountModel.user_id == user_id).order_by(AccountModel.id)
        return [account_to_domain(m) for m in self._session.execute(stmt).scalars()]

    def get(self, account_id: int, user_id: int) -> Account | None:
        m = self._fetch(account_id, user_id)
        return account_to_domain(m) if m else None

    def get_by_name(self, user_id: int, name: str) -> Account | None:
        stmt = select(AccountModel).where(
            AccountModel.user_id == user_id, AccountModel.name == name
        )
        m = self._session.execute(stmt).scalar_one_or_none()
        return account_to_domain(m) if m else None

    def add(self, account: Account) -> Account:
        m = AccountModel(
            user_id=account.user_id,
            name=account.name,
            kind=account.kind,
            balance=account.balance,
            created_at=account.created_at,
        )
        self._session.add(m)
        self._session.commit()
        self._session.refresh(m)
        return account_to_domain(m)

    def save(self, account: Account) -> Account:
        m = self._fetch(account.id, account.user_id)
        if m is None:
            raise LookupError(f"Account {account.id} not found")
        m.name = account.name
        m.kind = account.kind
        m.balance = account.balance
        self._session.commit()
        self._session.refresh(m)
        return account_to_domain(m)

    def delete(self, account_id: int) -> None:
        m = self._session.get(AccountModel, account_id)
        if m is not None:
            self._session.delete(m)
            self._session.commit()

    def _fetch(self, account_id: int, user_id: int) -> AccountModel | None:
        stmt = select(AccountModel).where(
            AccountModel.id == account_id, AccountModel.user_id == user_id
        )
        return self._session.execute(stmt).scalar_one_or_none()


class SqlAlchemyCategoryRepository:
    def __init__(self, session: Session):
        self._session = session

    def list_for_user(self, user_id: int) -> list[Category]:
        stmt = select(CategoryModel).where(CategoryModel.user_id == user_id).order_by(CategoryModel.id)
        return [category_to_domain(m) for m in self._session.execute(stmt).scalars()]

    def get(self, category_id: int, user_id: int) -> Category | None:
        m = self._fetch(category_id, user_id)
        return category_to_domain(m) if m else None

    def get_by_name(
        self, user_id: int, name: str, kind: TransactionKind
    ) -> Category | None:
        stmt = select(CategoryModel).where(
            CategoryModel.user_id == user_id,
            CategoryModel.name == name,
            CategoryModel.kind == kind,
        )
        m = self._session.execute(stmt).scalar_one_or_none()
        return category_to_domain(m) if m else None

    def add(self, category: Category) -> Category:
        m = CategoryModel(
            user_id=category.user_id,
            name=category.name,
            kind=category.kind,
        )
        self._session.add(m)
        self._session.commit()
        self._session.refresh(m)
        return category_to_domain(m)

    def save(self, category: Category) -> Category:
        m = self._fetch(category.id, category.user_id)
        if m is None:
            raise LookupError(f"Category {category.id} not found")
        m.name = category.name
        self._session.commit()
        self._session.refresh(m)
        return category_to_domain(m)

    def delete(self, category_id: int) -> None:
        m = self._session.get(CategoryModel, category_id)
        if m is not None:
            self._session.delete(m)
            self._session.commit()

    def _fetch(self, category_id: int, user_id: int) -> CategoryModel | None:
        stmt = select(CategoryModel).where(
            CategoryModel.id == category_id, CategoryModel.user_id == user_id
        )
        return self._session.execute(stmt).scalar_one_or_none()


class SqlAlchemyTransactionRepository:
    def __init__(self, session: Session):
        self._session = session

    def list_for_user(
        self,
        user_id: int,
        *,
        account_id: int | None = None,
        category_id: int | None = None,
    ) -> list[Transaction]:
        stmt = (
            select(TransactionModel)
            .join(AccountModel, AccountModel.id == TransactionModel.account_id)
            .where(AccountModel.user_id == user_id)
            .order_by(TransactionModel.happened_at.desc(), TransactionModel.id.desc())
        )
        if account_id is not None:
            stmt = stmt.where(TransactionModel.account_id == account_id)
        if category_id is not None:
            stmt = stmt.where(TransactionModel.category_id == category_id)
        return [transaction_to_domain(m) for m in self._session.execute(stmt).scalars()]

    def add(self, transaction: Transaction) -> Transaction:
        m = TransactionModel(
            account_id=transaction.account_id,
            category_id=transaction.category_id,
            amount=transaction.amount,
            kind=transaction.kind,
            note=transaction.note,
            happened_at=transaction.happened_at,
        )
        self._session.add(m)
        self._session.commit()
        self._session.refresh(m)
        return transaction_to_domain(m)

    def sum_for_category_in_period(
        self,
        user_id: int,
        category_id: int,
        period_start: datetime,
        period_end: datetime,
    ) -> float:
        stmt = (
            select(func.coalesce(func.sum(TransactionModel.amount), 0.0))
            .join(AccountModel, AccountModel.id == TransactionModel.account_id)
            .where(
                and_(
                    AccountModel.user_id == user_id,
                    TransactionModel.category_id == category_id,
                    TransactionModel.happened_at >= period_start,
                    TransactionModel.happened_at < period_end,
                )
            )
        )
        return float(self._session.execute(stmt).scalar_one())


class SqlAlchemyBudgetRepository:
    def __init__(self, session: Session):
        self._session = session

    def list_for_user(self, user_id: int) -> list[Budget]:
        stmt = (
            select(BudgetModel)
            .where(BudgetModel.user_id == user_id)
            .order_by(BudgetModel.year.desc(), BudgetModel.month.desc(), BudgetModel.id)
        )
        return [budget_to_domain(m) for m in self._session.execute(stmt).scalars()]

    def get(self, budget_id: int, user_id: int) -> Budget | None:
        stmt = select(BudgetModel).where(
            BudgetModel.id == budget_id, BudgetModel.user_id == user_id
        )
        m = self._session.execute(stmt).scalar_one_or_none()
        return budget_to_domain(m) if m else None

    def get_for_period(
        self, user_id: int, category_id: int, year: int, month: int
    ) -> Budget | None:
        stmt = select(BudgetModel).where(
            BudgetModel.user_id == user_id,
            BudgetModel.category_id == category_id,
            BudgetModel.year == year,
            BudgetModel.month == month,
        )
        m = self._session.execute(stmt).scalar_one_or_none()
        return budget_to_domain(m) if m else None

    def upsert(self, budget: Budget) -> Budget:
        stmt = select(BudgetModel).where(
            BudgetModel.user_id == budget.user_id,
            BudgetModel.category_id == budget.category_id,
            BudgetModel.year == budget.year,
            BudgetModel.month == budget.month,
        )
        existing = self._session.execute(stmt).scalar_one_or_none()
        if existing is not None:
            existing.limit_amount = budget.limit_amount
            self._session.commit()
            self._session.refresh(existing)
            return budget_to_domain(existing)
        m = BudgetModel(
            user_id=budget.user_id,
            category_id=budget.category_id,
            year=budget.year,
            month=budget.month,
            limit_amount=budget.limit_amount,
        )
        self._session.add(m)
        self._session.commit()
        self._session.refresh(m)
        return budget_to_domain(m)

    def delete(self, budget_id: int) -> None:
        m = self._session.get(BudgetModel, budget_id)
        if m is not None:
            self._session.delete(m)
            self._session.commit()


class SqlAlchemyAnalyticsRepository:
    def __init__(self, session: Session):
        self._session = session

    def category_totals(
        self, user_id: int, period_start: datetime, period_end: datetime
    ) -> list[CategoryTotal]:
        stmt = (
            select(
                CategoryModel.id,
                CategoryModel.name,
                CategoryModel.kind,
                func.coalesce(func.sum(TransactionModel.amount), 0.0).label("total"),
            )
            .select_from(TransactionModel)
            .join(AccountModel, AccountModel.id == TransactionModel.account_id)
            .join(CategoryModel, CategoryModel.id == TransactionModel.category_id)
            .where(
                and_(
                    AccountModel.user_id == user_id,
                    TransactionModel.happened_at >= period_start,
                    TransactionModel.happened_at < period_end,
                )
            )
            .group_by(CategoryModel.id, CategoryModel.name, CategoryModel.kind)
            .order_by(CategoryModel.name)
        )
        return [
            CategoryTotal(
                category_id=row.id,
                category_name=row.name,
                kind=row.kind,
                total=float(row.total),
            )
            for row in self._session.execute(stmt)
        ]

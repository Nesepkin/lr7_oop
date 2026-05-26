from calendar import monthrange
from dataclasses import dataclass
from datetime import datetime, timezone

from domain.entities import Transaction, TransactionKind
from domain.errors import NotFoundError, ValidationError
from domain.repositories import (
    AccountRepository,
    BudgetRepository,
    CategoryRepository,
    TransactionRepository,
)


@dataclass
class TransactionCreated:
    transaction: Transaction
    budget_warning: str | None


class TransactionUseCases:
    def __init__(
        self,
        transactions: TransactionRepository,
        accounts: AccountRepository,
        categories: CategoryRepository,
        budgets: BudgetRepository,
    ):
        self._transactions = transactions
        self._accounts = accounts
        self._categories = categories
        self._budgets = budgets

    def list(
        self,
        user_id: int,
        *,
        account_id: int | None = None,
        category_id: int | None = None,
    ) -> list[Transaction]:
        return self._transactions.list_for_user(
            user_id, account_id=account_id, category_id=category_id
        )

    def create(
        self,
        user_id: int,
        *,
        account_id: int,
        category_id: int,
        amount: float,
        note: str | None,
        happened_at: datetime | None,
    ) -> TransactionCreated:
        account = self._accounts.get(account_id, user_id)
        if account is None:
            raise NotFoundError("Account not found")

        category = self._categories.get(category_id, user_id)
        if category is None:
            raise NotFoundError("Category not found")

        if amount <= 0:
            raise ValidationError("Amount must be positive")

        when = happened_at or datetime.now(tz=timezone.utc)
        kind = category.kind

        signed_delta = amount if kind == TransactionKind.INCOME else -amount
        account.balance = float(account.balance) + signed_delta
        self._accounts.save(account)

        transaction = self._transactions.add(
            Transaction(
                id=None,
                account_id=account.id,
                category_id=category.id,
                amount=amount,
                kind=kind,
                note=note,
                happened_at=when,
            )
        )

        warning = self._budget_warning(user_id, category.id, kind, when)
        return TransactionCreated(transaction=transaction, budget_warning=warning)

    def _budget_warning(
        self,
        user_id: int,
        category_id: int,
        kind: TransactionKind,
        happened_at: datetime,
    ) -> str | None:
        if kind != TransactionKind.EXPENSE:
            return None
        budget = self._budgets.get_for_period(
            user_id, category_id, happened_at.year, happened_at.month
        )
        if budget is None:
            return None
        period_start = datetime(happened_at.year, happened_at.month, 1, tzinfo=happened_at.tzinfo)
        last_day = monthrange(happened_at.year, happened_at.month)[1]
        period_end = datetime(
            happened_at.year, happened_at.month, last_day, 23, 59, 59, tzinfo=happened_at.tzinfo
        )
        spent = self._transactions.sum_for_category_in_period(
            user_id, category_id, period_start, period_end
        )
        if spent > budget.limit_amount:
            return (
                f"Budget exceeded: spent {spent:.2f} of {budget.limit_amount:.2f} "
                f"for {happened_at.year}-{happened_at.month:02d}"
            )
        return None

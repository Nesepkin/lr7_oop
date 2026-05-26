from datetime import datetime, timezone

from domain.entities import Account
from domain.errors import ConflictError, NotFoundError
from domain.repositories import AccountRepository


class AccountUseCases:
    def __init__(self, accounts: AccountRepository):
        self._accounts = accounts

    def list(self, user_id: int) -> list[Account]:
        return self._accounts.list_for_user(user_id)

    def create(self, user_id: int, name: str, kind: str, balance: float) -> Account:
        if self._accounts.get_by_name(user_id, name) is not None:
            raise ConflictError("Account with this name already exists")
        account = Account(
            id=None,
            user_id=user_id,
            name=name,
            kind=kind,
            balance=balance,
            created_at=datetime.now(tz=timezone.utc),
        )
        return self._accounts.add(account)

    def update(
        self,
        user_id: int,
        account_id: int,
        *,
        name: str | None,
        balance: float | None,
    ) -> Account:
        account = self._require(account_id, user_id)
        if name and name != account.name:
            if self._accounts.get_by_name(user_id, name) is not None:
                raise ConflictError("Account with this name already exists")
            account.name = name
        if balance is not None:
            account.balance = balance
        return self._accounts.save(account)

    def delete(self, user_id: int, account_id: int) -> None:
        account = self._require(account_id, user_id)
        self._accounts.delete(account.id)

    def _require(self, account_id: int, user_id: int) -> Account:
        account = self._accounts.get(account_id, user_id)
        if account is None:
            raise NotFoundError("Account not found")
        return account

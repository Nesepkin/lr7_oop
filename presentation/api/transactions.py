from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from application.transactions import TransactionUseCases
from domain.entities import User
from infrastructure.repositories import (
    SqlAlchemyAccountRepository,
    SqlAlchemyBudgetRepository,
    SqlAlchemyCategoryRepository,
    SqlAlchemyTransactionRepository,
)
from presentation.deps import get_current_user, get_db
from presentation.responses import SuccessResponse
from presentation.schemas import (
    TransactionCreate,
    TransactionCreatedRead,
    TransactionRead,
)

router = APIRouter(prefix="/transactions", tags=["transactions"])


def _use_cases(session: Session = Depends(get_db)) -> TransactionUseCases:
    return TransactionUseCases(
        transactions=SqlAlchemyTransactionRepository(session),
        accounts=SqlAlchemyAccountRepository(session),
        categories=SqlAlchemyCategoryRepository(session),
        budgets=SqlAlchemyBudgetRepository(session),
    )


@router.get(
    "",
    response_model=SuccessResponse[list[TransactionRead]],
    summary="List transactions, optionally filtered by account or category",
)
def list_transactions(
    account_id: int | None = Query(default=None),
    category_id: int | None = Query(default=None),
    current: User = Depends(get_current_user),
    use_cases: TransactionUseCases = Depends(_use_cases),
) -> SuccessResponse[list[TransactionRead]]:
    txs = use_cases.list(current.id, account_id=account_id, category_id=category_id)
    return SuccessResponse(data=[TransactionRead.model_validate(t) for t in txs])


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=SuccessResponse[TransactionCreatedRead],
    summary="Record a transaction; emits a budget warning when an expense exceeds its limit",
)
def create_transaction(
    payload: TransactionCreate,
    current: User = Depends(get_current_user),
    use_cases: TransactionUseCases = Depends(_use_cases),
) -> SuccessResponse[TransactionCreatedRead]:
    result = use_cases.create(
        current.id,
        account_id=payload.account_id,
        category_id=payload.category_id,
        amount=payload.amount,
        note=payload.note,
        happened_at=payload.happened_at,
    )
    return SuccessResponse(
        code=201,
        message="created",
        data=TransactionCreatedRead(
            transaction=TransactionRead.model_validate(result.transaction),
            budget_warning=result.budget_warning,
        ),
    )

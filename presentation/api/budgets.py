from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from application.budgets import BudgetUseCases
from domain.entities import User
from infrastructure.repositories import (
    SqlAlchemyBudgetRepository,
    SqlAlchemyCategoryRepository,
)
from presentation.deps import get_current_user, get_db
from presentation.responses import StatusResponse, SuccessResponse
from presentation.schemas import BudgetRead, BudgetUpsert

router = APIRouter(prefix="/budgets", tags=["budgets"])


def _use_cases(session: Session = Depends(get_db)) -> BudgetUseCases:
    return BudgetUseCases(
        SqlAlchemyBudgetRepository(session),
        SqlAlchemyCategoryRepository(session),
    )


@router.get(
    "",
    response_model=SuccessResponse[list[BudgetRead]],
    summary="List monthly budgets",
)
def list_budgets(
    current: User = Depends(get_current_user),
    use_cases: BudgetUseCases = Depends(_use_cases),
) -> SuccessResponse[list[BudgetRead]]:
    budgets = use_cases.list(current.id)
    return SuccessResponse(data=[BudgetRead.model_validate(b) for b in budgets])


@router.put(
    "",
    status_code=status.HTTP_200_OK,
    response_model=SuccessResponse[BudgetRead],
    summary="Set or update the monthly limit for a category",
)
def upsert_budget(
    payload: BudgetUpsert,
    current: User = Depends(get_current_user),
    use_cases: BudgetUseCases = Depends(_use_cases),
) -> SuccessResponse[BudgetRead]:
    budget = use_cases.upsert(
        current.id,
        category_id=payload.category_id,
        year=payload.year,
        month=payload.month,
        limit_amount=payload.limit_amount,
    )
    return SuccessResponse(message="upserted", data=BudgetRead.model_validate(budget))


@router.delete(
    "/{budget_id}",
    response_model=StatusResponse,
    summary="Remove a budget",
)
def delete_budget(
    budget_id: int,
    current: User = Depends(get_current_user),
    use_cases: BudgetUseCases = Depends(_use_cases),
) -> StatusResponse:
    use_cases.delete(current.id, budget_id)
    return StatusResponse(code=200, message="deleted")

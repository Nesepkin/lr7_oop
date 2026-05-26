from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from application.accounts import AccountUseCases
from domain.entities import User
from infrastructure.repositories import SqlAlchemyAccountRepository
from presentation.deps import get_current_user, get_db
from presentation.responses import StatusResponse, SuccessResponse
from presentation.schemas import AccountCreate, AccountRead, AccountUpdate

router = APIRouter(prefix="/accounts", tags=["accounts"])


def _use_cases(session: Session = Depends(get_db)) -> AccountUseCases:
    return AccountUseCases(SqlAlchemyAccountRepository(session))


@router.get(
    "",
    response_model=SuccessResponse[list[AccountRead]],
    summary="List accounts owned by the authenticated user",
)
def list_accounts(
    current: User = Depends(get_current_user),
    use_cases: AccountUseCases = Depends(_use_cases),
) -> SuccessResponse[list[AccountRead]]:
    accounts = use_cases.list(current.id)
    return SuccessResponse(data=[AccountRead.model_validate(a) for a in accounts])


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=SuccessResponse[AccountRead],
    summary="Create a new account",
)
def create_account(
    payload: AccountCreate,
    current: User = Depends(get_current_user),
    use_cases: AccountUseCases = Depends(_use_cases),
) -> SuccessResponse[AccountRead]:
    account = use_cases.create(
        current.id, name=payload.name, kind=payload.kind, balance=payload.balance
    )
    return SuccessResponse(code=201, message="created", data=AccountRead.model_validate(account))


@router.patch(
    "/{account_id}",
    response_model=SuccessResponse[AccountRead],
    summary="Update an existing account",
)
def update_account(
    account_id: int,
    payload: AccountUpdate,
    current: User = Depends(get_current_user),
    use_cases: AccountUseCases = Depends(_use_cases),
) -> SuccessResponse[AccountRead]:
    account = use_cases.update(
        current.id, account_id, name=payload.name, balance=payload.balance
    )
    return SuccessResponse(data=AccountRead.model_validate(account))


@router.delete(
    "/{account_id}",
    response_model=StatusResponse,
    summary="Delete an account",
)
def delete_account(
    account_id: int,
    current: User = Depends(get_current_user),
    use_cases: AccountUseCases = Depends(_use_cases),
) -> StatusResponse:
    use_cases.delete(current.id, account_id)
    return StatusResponse(code=200, message="deleted")

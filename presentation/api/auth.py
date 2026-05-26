from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from application.auth import AuthUseCases
from domain.entities import User
from infrastructure.repositories import SqlAlchemyUserRepository
from presentation.deps import get_current_user, get_db
from presentation.responses import SuccessResponse
from presentation.schemas import (
    TokenResponse,
    UserCreate,
    UserLogin,
    UserRead,
)

router = APIRouter(prefix="/auth", tags=["auth"])


def _use_cases(session: Session = Depends(get_db)) -> AuthUseCases:
    return AuthUseCases(SqlAlchemyUserRepository(session))


def _to_token_response(result) -> TokenResponse:
    return TokenResponse(
        access_token=result.access_token,
        user=UserRead.model_validate(result.user),
    )


@router.post(
    "/register",
    status_code=status.HTTP_201_CREATED,
    response_model=SuccessResponse[TokenResponse],
    summary="Register a new user",
)
def register(
    payload: UserCreate,
    use_cases: AuthUseCases = Depends(_use_cases),
) -> SuccessResponse[TokenResponse]:
    result = use_cases.register(payload.email, payload.password)
    return SuccessResponse(code=201, message="registered", data=_to_token_response(result))


@router.post(
    "/login",
    response_model=SuccessResponse[TokenResponse],
    summary="Exchange credentials for an access token",
)
def login(
    payload: UserLogin,
    use_cases: AuthUseCases = Depends(_use_cases),
) -> SuccessResponse[TokenResponse]:
    result = use_cases.login(payload.email, payload.password)
    return SuccessResponse(data=_to_token_response(result))


@router.get(
    "/me",
    response_model=SuccessResponse[UserRead],
    summary="Get the authenticated user profile",
)
def me(current: User = Depends(get_current_user)) -> SuccessResponse[UserRead]:
    return SuccessResponse(data=UserRead.model_validate(current))

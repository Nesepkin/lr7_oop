from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from application.categories import CategoryUseCases
from domain.entities import User
from infrastructure.repositories import SqlAlchemyCategoryRepository
from presentation.deps import get_current_user, get_db
from presentation.responses import StatusResponse, SuccessResponse
from presentation.schemas import CategoryCreate, CategoryRead, CategoryUpdate

router = APIRouter(prefix="/categories", tags=["categories"])


def _use_cases(session: Session = Depends(get_db)) -> CategoryUseCases:
    return CategoryUseCases(SqlAlchemyCategoryRepository(session))


@router.get(
    "",
    response_model=SuccessResponse[list[CategoryRead]],
    summary="List user-owned categories",
)
def list_categories(
    current: User = Depends(get_current_user),
    use_cases: CategoryUseCases = Depends(_use_cases),
) -> SuccessResponse[list[CategoryRead]]:
    categories = use_cases.list(current.id)
    return SuccessResponse(data=[CategoryRead.model_validate(c) for c in categories])


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=SuccessResponse[CategoryRead],
    summary="Create a category for income or expense",
)
def create_category(
    payload: CategoryCreate,
    current: User = Depends(get_current_user),
    use_cases: CategoryUseCases = Depends(_use_cases),
) -> SuccessResponse[CategoryRead]:
    category = use_cases.create(current.id, name=payload.name, kind=payload.kind)
    return SuccessResponse(code=201, message="created", data=CategoryRead.model_validate(category))


@router.patch(
    "/{category_id}",
    response_model=SuccessResponse[CategoryRead],
    summary="Rename a category",
)
def update_category(
    category_id: int,
    payload: CategoryUpdate,
    current: User = Depends(get_current_user),
    use_cases: CategoryUseCases = Depends(_use_cases),
) -> SuccessResponse[CategoryRead]:
    category = use_cases.update(current.id, category_id, name=payload.name)
    return SuccessResponse(data=CategoryRead.model_validate(category))


@router.delete(
    "/{category_id}",
    response_model=StatusResponse,
    summary="Delete a category",
)
def delete_category(
    category_id: int,
    current: User = Depends(get_current_user),
    use_cases: CategoryUseCases = Depends(_use_cases),
) -> StatusResponse:
    use_cases.delete(current.id, category_id)
    return StatusResponse(code=200, message="deleted")

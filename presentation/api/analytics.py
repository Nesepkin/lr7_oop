from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from application.analytics import AnalyticsUseCases
from domain.entities import User
from infrastructure.repositories import SqlAlchemyAnalyticsRepository
from presentation.deps import get_current_user, get_db
from presentation.responses import SuccessResponse
from presentation.schemas import PeriodSummaryRead

router = APIRouter(prefix="/analytics", tags=["analytics"])


def _use_cases(session: Session = Depends(get_db)) -> AnalyticsUseCases:
    return AnalyticsUseCases(SqlAlchemyAnalyticsRepository(session))


@router.get(
    "/summary",
    response_model=SuccessResponse[PeriodSummaryRead],
    summary="Aggregate income and expense per category over a date range",
)
def get_summary(
    period_start: datetime = Query(..., description="Inclusive ISO-8601 lower bound"),
    period_end: datetime = Query(..., description="Exclusive ISO-8601 upper bound"),
    current: User = Depends(get_current_user),
    use_cases: AnalyticsUseCases = Depends(_use_cases),
) -> SuccessResponse[PeriodSummaryRead]:
    summary = use_cases.summary(current.id, period_start, period_end)
    return SuccessResponse(data=PeriodSummaryRead.model_validate(summary))

from dataclasses import dataclass
from datetime import datetime

from domain.entities import CategoryTotal, TransactionKind
from domain.errors import ValidationError
from domain.repositories import AnalyticsRepository


@dataclass
class PeriodSummary:
    period_start: datetime
    period_end: datetime
    total_income: float
    total_expense: float
    items: list[CategoryTotal]


class AnalyticsUseCases:
    def __init__(self, analytics: AnalyticsRepository):
        self._analytics = analytics

    def summary(
        self, user_id: int, period_start: datetime, period_end: datetime
    ) -> PeriodSummary:
        if period_end <= period_start:
            raise ValidationError("period_end must be greater than period_start")

        items = self._analytics.category_totals(user_id, period_start, period_end)
        total_income = sum(it.total for it in items if it.kind == TransactionKind.INCOME)
        total_expense = sum(it.total for it in items if it.kind == TransactionKind.EXPENSE)
        return PeriodSummary(
            period_start=period_start,
            period_end=period_end,
            total_income=total_income,
            total_expense=total_expense,
            items=items,
        )

from domain.entities import Budget
from domain.errors import NotFoundError
from domain.repositories import BudgetRepository, CategoryRepository


class BudgetUseCases:
    def __init__(self, budgets: BudgetRepository, categories: CategoryRepository):
        self._budgets = budgets
        self._categories = categories

    def list(self, user_id: int) -> list[Budget]:
        return self._budgets.list_for_user(user_id)

    def upsert(
        self,
        user_id: int,
        *,
        category_id: int,
        year: int,
        month: int,
        limit_amount: float,
    ) -> Budget:
        if self._categories.get(category_id, user_id) is None:
            raise NotFoundError("Category not found")
        return self._budgets.upsert(
            Budget(
                id=None,
                user_id=user_id,
                category_id=category_id,
                year=year,
                month=month,
                limit_amount=limit_amount,
            )
        )

    def delete(self, user_id: int, budget_id: int) -> None:
        budget = self._budgets.get(budget_id, user_id)
        if budget is None:
            raise NotFoundError("Budget not found")
        self._budgets.delete(budget.id)

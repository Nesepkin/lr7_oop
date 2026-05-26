from domain.entities import Category, TransactionKind
from domain.errors import ConflictError, NotFoundError
from domain.repositories import CategoryRepository


class CategoryUseCases:
    def __init__(self, categories: CategoryRepository):
        self._categories = categories

    def list(self, user_id: int) -> list[Category]:
        return self._categories.list_for_user(user_id)

    def create(self, user_id: int, name: str, kind: TransactionKind) -> Category:
        if self._categories.get_by_name(user_id, name, kind) is not None:
            raise ConflictError("Category with this name and kind already exists")
        category = Category(id=None, user_id=user_id, name=name, kind=kind)
        return self._categories.add(category)

    def update(
        self, user_id: int, category_id: int, *, name: str | None
    ) -> Category:
        category = self._require(category_id, user_id)
        if name and name != category.name:
            if self._categories.get_by_name(user_id, name, category.kind) is not None:
                raise ConflictError("Category with this name and kind already exists")
            category.name = name
        return self._categories.save(category)

    def delete(self, user_id: int, category_id: int) -> None:
        category = self._require(category_id, user_id)
        self._categories.delete(category.id)

    def _require(self, category_id: int, user_id: int) -> Category:
        category = self._categories.get(category_id, user_id)
        if category is None:
            raise NotFoundError("Category not found")
        return category

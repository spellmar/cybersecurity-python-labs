from typing import Annotated

from fastapi import APIRouter, Path

from labs.lab03 import repository
from labs.lab03.schemas import CategoryCreate, CategoryRead

router = APIRouter(prefix="/categories", tags=["categories"])

ERROR_RESPONSES = {
    404: {"description": "Категорію не знайдено"},
    409: {"description": "Дублікат назви або категорія містить записи"},
}


@router.get(
    "",
    response_model=list[CategoryRead],
    summary="Список категорій",
)
def list_categories() -> list[dict]:
    """Повернути всі категорії за зростанням id."""
    return repository.list_categories()


@router.post(
    "",
    response_model=CategoryRead,
    status_code=201,
    summary="Створити категорію",
    responses={409: ERROR_RESPONSES[409]},
)
def create_category(body: CategoryCreate) -> dict:
    """Створити нову категорію."""
    return repository.create_category(body.name)


@router.delete(
    "/{category_id}",
    status_code=204,
    summary="Видалити порожню категорію",
    responses=ERROR_RESPONSES,
)
def delete_category(
    category_id: Annotated[int, Path(gt=0, description="Ідентифікатор категорії")],
) -> None:
    """Видалити категорію, у якій немає записів."""
    repository.delete_category(category_id)

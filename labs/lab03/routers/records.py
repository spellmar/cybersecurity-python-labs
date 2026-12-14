from typing import Annotated

from fastapi import APIRouter, Path, Query

from labs.lab03 import repository
from labs.lab03.schemas import (
    RecordBulk,
    RecordCreate,
    RecordRead,
    RecordReplace,
    Status,
)

router = APIRouter(prefix="/records", tags=["records"])

RecordId = Annotated[int, Path(gt=0, description="Ідентифікатор запису")]
NOT_FOUND = {404: {"description": "Запис або категорію не знайдено"}}
CONFLICT = {409: {"description": "Дублікат code"}}


@router.get(
    "",
    response_model=list[RecordRead],
    summary="Список записів з фільтрами",
)
def list_records(
    category_id: Annotated[
        int | None, Query(gt=0, description="Лише записи цієї категорії")
    ] = None,
    status: Annotated[Status | None, Query(description="Лише з цим статусом")] = None,
    min_value: Annotated[
        int | None, Query(ge=0, description="value >= min_value")
    ] = None,
    q: Annotated[
        str | None,
        Query(min_length=1, max_length=120, description="Підрядок у title"),
    ] = None,
    limit: Annotated[int, Query(ge=1, le=100, description="Максимум записів")] = 20,
    offset: Annotated[int, Query(ge=0, description="Скільки пропустити")] = 0,
) -> list[dict]:
    """Повернути записи за id зростаючи; фільтри поєднуються через AND."""
    return repository.list_records(
        category_id=category_id,
        status=status,
        min_value=min_value,
        q=q,
        limit=limit,
        offset=offset,
    )


@router.post(
    "/bulk",
    response_model=list[RecordRead],
    status_code=201,
    summary="Пакетне створення записів",
    responses={**NOT_FOUND, **CONFLICT},
)
def create_records_bulk(items: RecordBulk) -> list[dict]:
    """Створити від 1 до 100 записів в одній транзакції (все або нічого)."""
    return repository.create_records_bulk([item.model_dump() for item in items])


@router.post(
    "",
    response_model=RecordRead,
    status_code=201,
    summary="Створити запис",
    responses={**NOT_FOUND, **CONFLICT},
)
def create_record(body: RecordCreate) -> dict:
    """Створити один запис."""
    return repository.create_record(body.model_dump())


@router.get(
    "/{record_id}",
    response_model=RecordRead,
    summary="Отримати запис",
    responses=NOT_FOUND,
)
def get_record(record_id: RecordId) -> dict:
    """Повернути запис за id."""
    return repository.get_record(record_id)


@router.put(
    "/{record_id}",
    response_model=RecordRead,
    summary="Замінити запис",
    responses={**NOT_FOUND, **CONFLICT},
)
def replace_record(record_id: RecordId, body: RecordReplace) -> dict:
    """Повністю замінити всі змінювані поля запису."""
    return repository.replace_record(record_id, body.model_dump())


@router.delete(
    "/{record_id}",
    status_code=204,
    summary="Видалити запис",
    responses=NOT_FOUND,
)
def delete_record(record_id: RecordId) -> None:
    """Видалити запис за id."""
    repository.delete_record(record_id)

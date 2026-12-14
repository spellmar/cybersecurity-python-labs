from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

from labs.lab03.config import MAX_VALUE

EventCount = Annotated[int, Field(strict=True, ge=0, le=MAX_VALUE)]
Status = Literal["new", "in_progress", "done"]


class CategoryCreate(BaseModel):
    """Тіло запиту для створення категорії."""

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    name: str = Field(min_length=2, max_length=40)


class CategoryRead(CategoryCreate):
    """Категорія у відповіді."""

    id: int


class RecordCreate(BaseModel):
    """Тіло запиту для створення запису."""

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    code: str = Field(min_length=3, max_length=40)
    title: str = Field(min_length=3, max_length=120)
    category_id: int = Field(gt=0)
    value: EventCount
    status: Status


class RecordReplace(RecordCreate):
    """Тіло запиту для повної заміни запису (PUT)."""


class RecordRead(RecordCreate):
    """Запис у відповіді."""

    id: int
    category_name: str


RecordBulk = Annotated[list[RecordCreate], Field(min_length=1, max_length=100)]

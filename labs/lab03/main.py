import logging
import sqlite3
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from labs.lab03 import repository
from labs.lab03.config import DOMAIN, UNIT
from labs.lab03.database import initialize_database
from labs.lab03.routers import categories, records
from shared import student

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    """Створити відсутні таблиці під час запуску."""
    initialize_database()
    yield


app = FastAPI(
    title="Облік подій автентифікації",
    description=(
        f"{DOMAIN}. Один запис описує кількість подій певного типу "
        f"за навчальний інтервал. Одиниця вимірювання: {UNIT}."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(categories.router)
app.include_router(records.router)


@app.exception_handler(repository.NotFoundError)
async def not_found_handler(_: Request, error: repository.NotFoundError):
    """404: запис або категорія не існує."""
    return JSONResponse(status_code=404, content={"detail": str(error)})


@app.exception_handler(repository.ConflictError)
async def conflict_handler(_: Request, error: repository.ConflictError):
    """409: дублікат або порушення зв’язку."""
    logger.info("Конфлікт даних: %s", error)
    message = "Порушення унікальності або зв’язків між даними"
    text = str(error)
    if "categories.name" in text:
        message = "Категорія з такою назвою вже існує"
    elif "records.code" in text:
        message = "Запис з таким code вже існує"
    elif "Категорія містить записи" in text:
        message = "Категорія містить записи"
    return JSONResponse(status_code=409, content={"detail": message})


@app.exception_handler(sqlite3.Error)
async def database_error_handler(_: Request, error: sqlite3.Error):
    """500: технічні помилки бази без деталей для клієнта."""
    logger.exception("Помилка бази даних: %s", error)
    return JSONResponse(
        status_code=500, content={"detail": "Внутрішня помилка сервера"}
    )


@app.get("/ping", summary="Перевірка доступності API")
def ping() -> dict[str, str]:
    """Повернути стан сервісу."""
    return {"status": "ok"}


@app.get("/student", summary="Дані студента")
def get_student() -> dict:
    """Повернути ПІБ, групу та номер варіанта."""
    return {
        "student_name": student.STUDENT_NAME,
        "group_name": student.GROUP_NAME,
        "variant_number": student.VARIANT_NUMBER,
    }

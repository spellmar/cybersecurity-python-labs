import sqlite3
from contextlib import closing
from typing import Any

from labs.lab03.database import get_connection

RECORD_SELECT = (
    "SELECT r.id, r.code, r.title, r.category_id, "
    "c.name AS category_name, r.value, r.status "
    "FROM records r JOIN categories c ON c.id = r.category_id"
)


class NotFoundError(Exception):
    """Запис або категорія не існує."""


class ConflictError(Exception):
    """Порушення унікальності або зв’язків."""


def _connect() -> sqlite3.Connection:
    """Відкрити з’єднання, що повертає рядки як словники."""
    connection = get_connection()
    connection.row_factory = sqlite3.Row
    return connection


def _raise_conflict(error: sqlite3.IntegrityError) -> None:
    """Перетворити UNIQUE/FOREIGN KEY-помилки на ConflictError."""
    message = str(error)
    if "UNIQUE" in message or "FOREIGN KEY" in message:
        raise ConflictError(message) from error
    raise error


def _category_exists(connection: sqlite3.Connection, category_id: int) -> bool:
    row = connection.execute(
        "SELECT 1 FROM categories WHERE id = ?", (category_id,)
    ).fetchone()
    return row is not None


def _fetch_record(connection: sqlite3.Connection, record_id: int) -> dict | None:
    row = connection.execute(
        RECORD_SELECT + " WHERE r.id = ?", (record_id,)
    ).fetchone()
    return dict(row) if row else None


def _record_params(data: dict[str, Any]) -> tuple:
    return (
        data["code"],
        data["title"],
        data["category_id"],
        data["value"],
        data["status"],
    )


def _insert_record(connection: sqlite3.Connection, data: dict[str, Any]) -> int:
    """Додати запис у відкритій транзакції та повернути його id."""
    if not _category_exists(connection, data["category_id"]):
        raise NotFoundError("Категорію не знайдено")
    cursor = connection.execute(
        "INSERT INTO records (code, title, category_id, value, status) "
        "VALUES (?, ?, ?, ?, ?)",
        _record_params(data),
    )
    return cursor.lastrowid


# ---------- Категорії ----------


def create_category(name: str) -> dict:
    """Створити категорію."""
    with closing(_connect()) as connection:
        try:
            with connection:
                cursor = connection.execute(
                    "INSERT INTO categories (name) VALUES (?)", (name,)
                )
                category_id = cursor.lastrowid
        except sqlite3.IntegrityError as error:
            _raise_conflict(error)
        return {"id": category_id, "name": name}


def list_categories() -> list[dict]:
    """Отримати всі категорії за зростанням id."""
    with closing(_connect()) as connection:
        rows = connection.execute(
            "SELECT id, name FROM categories ORDER BY id"
        ).fetchall()
        return [dict(row) for row in rows]


def delete_category(category_id: int) -> None:
    """Видалити порожню категорію."""
    with closing(_connect()) as connection:
        try:
            with connection:
                if not _category_exists(connection, category_id):
                    raise NotFoundError("Категорію не знайдено")
                used = connection.execute(
                    "SELECT COUNT(*) FROM records WHERE category_id = ?",
                    (category_id,),
                ).fetchone()[0]
                if used:
                    raise ConflictError("Категорія містить записи")
                connection.execute(
                    "DELETE FROM categories WHERE id = ?", (category_id,)
                )
        except sqlite3.IntegrityError as error:
            _raise_conflict(error)


# ---------- Записи ----------


def create_record(data: dict[str, Any]) -> dict:
    """Створити один запис."""
    with closing(_connect()) as connection:
        try:
            with connection:
                record_id = _insert_record(connection, data)
        except sqlite3.IntegrityError as error:
            _raise_conflict(error)
        return _fetch_record(connection, record_id)


def get_record(record_id: int) -> dict:
    """Отримати запис за id."""
    with closing(_connect()) as connection:
        record = _fetch_record(connection, record_id)
        if record is None:
            raise NotFoundError("Запис не знайдено")
        return record


def list_records(
    category_id: int | None = None,
    status: str | None = None,
    min_value: int | None = None,
    q: str | None = None,
    limit: int = 20,
    offset: int = 0,
) -> list[dict]:
    """Отримати записи з фільтрами та поділом на сторінки."""
    conditions: list[str] = []
    params: list[Any] = []
    if category_id is not None:
        conditions.append("r.category_id = ?")
        params.append(category_id)
    if status is not None:
        conditions.append("r.status = ?")
        params.append(status)
    if min_value is not None:
        conditions.append("r.value >= ?")
        params.append(min_value)
    if q is not None:
        conditions.append("instr(r.title, ?) > 0")
        params.append(q)

    sql = RECORD_SELECT
    if conditions:
        sql += " WHERE " + " AND ".join(conditions)
    sql += " ORDER BY r.id LIMIT ? OFFSET ?"
    params.extend([limit, offset])

    with closing(_connect()) as connection:
        rows = connection.execute(sql, params).fetchall()
        return [dict(row) for row in rows]


def replace_record(record_id: int, data: dict[str, Any]) -> dict:
    """Повністю замінити змінювані поля запису."""
    with closing(_connect()) as connection:
        try:
            with connection:
                exists = connection.execute(
                    "SELECT 1 FROM records WHERE id = ?", (record_id,)
                ).fetchone()
                if exists is None:
                    raise NotFoundError("Запис не знайдено")
                if not _category_exists(connection, data["category_id"]):
                    raise NotFoundError("Категорію не знайдено")
                connection.execute(
                    "UPDATE records SET code = ?, title = ?, category_id = ?, "
                    "value = ?, status = ? WHERE id = ?",
                    (*_record_params(data), record_id),
                )
        except sqlite3.IntegrityError as error:
            _raise_conflict(error)
        return _fetch_record(connection, record_id)


def delete_record(record_id: int) -> None:
    """Видалити запис."""
    with closing(_connect()) as connection:
        with connection:
            exists = connection.execute(
                "SELECT 1 FROM records WHERE id = ?", (record_id,)
            ).fetchone()
            if exists is None:
                raise NotFoundError("Запис не знайдено")
            connection.execute("DELETE FROM records WHERE id = ?", (record_id,))


def create_records_bulk(items: list[dict[str, Any]]) -> list[dict]:
    """Створити пакет записів в одній транзакції (все або нічого)."""
    with closing(_connect()) as connection:
        try:
            with connection:
                ids = [_insert_record(connection, item) for item in items]
        except sqlite3.IntegrityError as error:
            _raise_conflict(error)
        return [_fetch_record(connection, record_id) for record_id in ids]
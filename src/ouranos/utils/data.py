import contextlib
import platform
import sqlite3
import uuid
from datetime import UTC, datetime
from pathlib import Path

from ..job import model as j_model
from ..worker import model as w_model
from .config import TABLES, TYPE_MAPPING

_WORKER_COLUMNS = list(TABLES["workers"])

__all__ = [
    "init_db",
    "register_workers",
    "update_worker_started_at",
    "update_worker_status",
]

# Configure sqlite3
sqlite3.register_adapter(uuid.UUID, lambda u: u.bytes)
sqlite3.register_converter(TYPE_MAPPING[uuid.UUID], lambda b: uuid.UUID(bytes=b))

sqlite3.register_adapter(w_model.Status, lambda e: e.value)
sqlite3.register_converter(
    TYPE_MAPPING[w_model.Status], lambda vc: w_model.Status(vc.decode("utf-8"))
)

sqlite3.register_adapter(j_model.Status, lambda e: e.value)
sqlite3.register_converter(
    TYPE_MAPPING[j_model.Status], lambda vc: j_model.Status(vc.decode("utf-8"))
)

sqlite3.register_adapter(datetime, lambda dt: dt.isoformat())
sqlite3.register_converter(
    TYPE_MAPPING[datetime], lambda ts: datetime.fromisoformat(ts.decode("utf-8"))
)


def init_db(db_path: str | Path):

    with _connect_to_db(db_path) as connection_:
        cursor = connection_.cursor()
        for table, table_config in TABLES.items():
            cursor.execute(_create_table_sql_cmd(table, table_config))


def register_workers(db_path: str | Path, worker_names: list[str]):

    with _connect_to_db(db_path) as connection_:
        cursor = connection_.cursor()
        for w_name in worker_names:
            cursor.execute(
                (
                    f"INSERT OR IGNORE INTO workers ({', '.join(TABLES['workers'])}) "
                    "VALUES (?, ?, ?, ?, ?, ?)"
                ),
                (
                    uuid.uuid4(),
                    w_name,
                    platform.node(),
                    w_model.Status.OFFLINE,
                    None,
                    datetime.now(UTC),
                ),
            )


def get_workers(db_path: str | Path):

    with _connect_to_db(db_path) as c:
        cursor = c.cursor()
        cursor.execute(f"SELECT {', '.join(_WORKER_COLUMNS)} FROM workers")
        result = cursor.fetchall()

    return result


def update_worker_status(db_path: str | Path, worker_name: str, status: w_model.Status):

    _update(
        db_path=db_path,
        table="workers",
        set_name="status",
        set_value=status,
        where_name="name",
        where_value=worker_name,
    )


def update_worker_started_at(
    db_path: str | Path, worker_name: str, started_at: datetime
):

    _update(
        db_path=db_path,
        table="workers",
        set_name="started_at",
        set_value=started_at,
        where_name="name",
        where_value=worker_name,
    )


def _create_table_sql_cmd(table_name: str, table_config: dict):

    columns = [
        f"{column_name} {column_type}"
        for column_name, column_type in table_config.items()
    ]

    return f"CREATE TABLE IF NOT EXISTS {table_name}({','.join(columns)})"


@contextlib.contextmanager
def _connect_to_db(db_path: str | Path):
    c = sqlite3.connect(str(db_path), detect_types=sqlite3.PARSE_DECLTYPES)
    try:
        with c:
            yield c
    finally:
        c.close()


def _update(
    db_path: str | Path,
    table: str,
    set_name: str,
    set_value: str,
    where_name: str,
    where_value: w_model.Status | datetime,
):

    with _connect_to_db(db_path) as connection_:
        cursor = connection_.cursor()
        cursor.execute(
            f"UPDATE {table} SET {set_name} = ? WHERE {where_name} = ?",
            (set_value, where_value),
        )

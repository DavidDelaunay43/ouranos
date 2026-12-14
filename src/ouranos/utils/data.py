import contextlib
from datetime import datetime, timezone
from pathlib import Path
import platform
import uuid

import sqlite3

from . import config
from .. import worker

__all__ = [
    "init_db",
    "register_workers",
    "update_worker_status",
    "update_worker_started_at",
]


# Configure sqlite3
sqlite3.register_adapter(uuid.UUID, lambda u: u.bytes)
sqlite3.register_converter("UUID", lambda b: uuid.UUID(bytes=b))

sqlite3.register_adapter(worker.Status, lambda e: e.value)
sqlite3.register_converter("WORKER_STATUS", lambda vc: worker.Status(vc.decode("utf-8")))

sqlite3.register_adapter(datetime, lambda dt: dt.isoformat())
sqlite3.register_converter("TIMESTAMP", lambda ts: datetime.fromisoformat(ts.decode("utf-8")))


def init_db(db_path: str | Path):

    with _connect_to_db(db_path) as connection_:
        cursor = connection_.cursor()
        for table, config_ in config.TABLES.items():
            cursor.execute(
                _create_table_sql_cmd(table, config_)
            )


def register_workers(db_path: str | Path, worker_names: list[str]):

    with _connect_to_db(db_path) as connection_:
        cursor = connection_.cursor()
        for w_name in worker_names:
            cursor.execute(
                (
                    f"INSERT OR IGNORE INTO workers ({', '.join(config.TABLES['workers'])}) "
                    "VALUES (?, ?, ?, ?, ?, ?)"
                ),
                (uuid.uuid4(), w_name, platform.node(), worker.Status.OFFLINE, None, datetime.now(timezone.utc))
            )


def update_worker_status(worker_name: str, status: worker.Status):

    _update(
        db_path     = config.DB_PATH,
        table       = "workers",
        set_name    = "status",
        set_value   = status,
        where_name  = "name",
        where_value = worker_name
    )


def update_worker_started_at(worker_name: str, started_at: datetime):

    _update(
        db_path     = config.DB_PATH,
        table       = "workers",
        set_name    = "started_at",
        set_value   = started_at,
        where_name  = "name",
        where_value = worker_name
    )


def _create_table_sql_cmd(table_name: str, config: dict):

    columns = [
        f"{column_name} {column_type}"
        for column_name, column_type in config.items()
    ]

    return (
        f"CREATE TABLE IF NOT EXISTS {table_name}"
        f"({','.join(columns)})"
    )


@ contextlib.contextmanager
def _connect_to_db(db_path: str | Path):
    c = sqlite3.connect(str(db_path), detect_types=sqlite3.PARSE_DECLTYPES)
    try:
        with c:
            yield c
    finally:
        c.close()


def _update(
        db_path: str | Path,
        table : str,
        set_name: str,
        set_value: str,
        where_name: str,
        where_value: worker.Status | datetime
        ):

    with _connect_to_db(db_path) as connection_:
        cursor = connection_.cursor()
        cursor.execute(
            f"UPDATE {table} SET {set_name} = ? WHERE {where_name} = ?",
            (set_value, where_value)
        )

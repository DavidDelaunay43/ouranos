from datetime import datetime, timezone
from pathlib import Path
import platform
import uuid

import sqlite3

from . import config, worker


def create_table_sql_cmd(table_name: str, config: dict):

    columns = [
        f"{column_name} {column_type}"
        for column_name, column_type in config.items()
    ]

    return (
        f"CREATE TABLE IF NOT EXISTS {table_name}"
        f"({','.join(columns)})"
    )


def connection(db_path: str):
    return sqlite3.connect(db_path, detect_types=sqlite3.PARSE_DECLTYPES)


def init_db(db_path: Path):

    sqlite3.register_adapter(uuid.UUID, lambda u: u.bytes)
    sqlite3.register_converter("UUID", lambda b: uuid.UUID(bytes=b))

    sqlite3.register_adapter(worker.Status, lambda e: e.value)
    sqlite3.register_converter("VARCHAR", lambda vc: worker.Status(vc.decode("utf-8")))

    sqlite3.register_adapter(datetime, lambda dt: dt.isoformat())
    sqlite3.register_converter("TIMESTAMP", lambda ts: datetime.fromisoformat(ts.decode("utf-8")))

    connection_ = connection(db_path)

    with connection_:
        cursor = connection_.cursor()
        for table, config_ in config.TABLES.items():
            cursor.execute(
                create_table_sql_cmd(table, config_)
            )

        for worker_name in config.WORKERS:
            cursor.execute(
                "INSERT INTO workers (id, name, hostname, status, started_at) VALUES (?, ?, ?, ?, ?)",
                (uuid.uuid4(), worker_name, platform.node(), worker.Status.IDLE, datetime.now(timezone.utc))
            )

        connection_.commit()

    return connection_

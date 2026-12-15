import contextlib
from datetime import datetime, timezone
import uuid

import sqlite3

from ouranos.utils import data
from ouranos.utils.config import TYPE_MAPPING
from ouranos.worker import model as w_model
from ouranos.job import model as j_model


def test_sqlite_adapters_and_converters():

    @contextlib.contextmanager
    def _connect_to_db_in_memory():
        c = sqlite3.connect(":memory:", detect_types=sqlite3.PARSE_DECLTYPES)
        try:
            with c:
                yield c
        finally:
            c.close()

    table = "test_types"

    test_uuid          = uuid.uuid4()
    test_worker_status = next(iter(w_model.Status))
    test_job_status    = next(iter(j_model.Status))
    test_datetime      = datetime.now(timezone.utc)

    with _connect_to_db_in_memory() as connection:

        connection.execute(
            (
                f"CREATE TABLE {table} ("
                f"id {TYPE_MAPPING[uuid.UUID]},"
                f"worker_status {TYPE_MAPPING[w_model.Status]},"
                f"job_status {TYPE_MAPPING[j_model.Status]},"
                f"created_at {TYPE_MAPPING[datetime]}"
                ")"
            )
        )

        connection.execute(
            f"INSERT INTO {table} VALUES (?, ?, ?, ?)",
            (test_uuid, test_worker_status, test_job_status, test_datetime)
        )

        row = connection.execute(f"SELECT id, worker_status, job_status, created_at FROM {table}").fetchone()

        assert row is not None
        assert isinstance(row[0], uuid.UUID) and row[0] == test_uuid
        assert isinstance(row[1], w_model.Status) and row[1] == test_worker_status
        assert isinstance(row[2], j_model.Status) and row[2] == test_job_status
        assert isinstance(row[3], datetime) and row[3] == test_datetime

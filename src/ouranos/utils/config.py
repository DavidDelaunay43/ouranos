from dataclasses import fields
from datetime import datetime
from pathlib import Path
from typing import get_args, get_origin
import uuid

from ..job import model as j_model
from ..worker import model as w_model

WORKSPACE_PATH = DB_PATH = Path(__file__).parents[3].joinpath("workspace")
if not WORKSPACE_PATH.exists():
    WORKSPACE_PATH.mkdir()

DB_PATH = WORKSPACE_PATH.joinpath("ouranos.db")

TYPE_MAPPING = {
    uuid.UUID:      "UUID",
    str:            "CHAR",
    int:            "INT",
    datetime:       "TIMESTAMP",
    w_model.Status: "WORKER_STATUS",
    j_model.Status: "JOB_STATUS",
}

def _generate_table_schema(cls):

    schema = {}
    for f in fields(cls):
        if "sql_type" in f.metadata:
            schema[f.name] = f.metadata["sql_type"]
            continue

        py_type = f.type
        if get_origin(py_type) is not None:
            py_type = [t for t in get_args(py_type) if t is not type(None)][0]

        schema[f.name] = TYPE_MAPPING.get(py_type, "TEXT")

    return schema

TABLES = {
    "workers": _generate_table_schema(w_model.Worker),
    "jobs": _generate_table_schema(j_model.Job),
}

WORKERS = ["Greu", "Dreu"]

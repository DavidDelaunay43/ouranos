import importlib.resources
from pathlib import Path


DB_PATH = Path(__file__).parents[3].joinpath("workspace", "ouranos.db")

TABLES = {
    "workers": {
        "id":             "UUID",
        "name":           "CHAR",
        "hostname":       "CHAR",
        "status":         "VARCHAR(20)",
        "current_job_id": "UUID",
        "started_at":     "TIMESTAMP",
    },
    "jobs": {
        "id":                  "UUID",
        "status":              "VARCHAR(20)",
        "input_path":          "CHAR",
        "worspace_path":       "CHAR",
        "created_at":          "DATETIME",
        "started_at":          "DATETIME",
        "finished_at":         "DATETIME",
        "output_path":         "CHAR",
        "log_path":            "CHAR",
        "error_message":       "TEXT",
        "username":            "CHAR",
        "WORKER_ID":           "UUID",
        "blender_command":     "TEXT",
        "blender_log_path":    "CHAR",
        "blender_return_code": "INT",
    }
}

WORKERS = ["Greu"]

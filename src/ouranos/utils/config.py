from pathlib import Path

WORKSPACE_PATH = DB_PATH = Path(__file__).parents[3].joinpath("workspace")
if not WORKSPACE_PATH.exists():
    WORKSPACE_PATH.mkdir()

DB_PATH = WORKSPACE_PATH.joinpath("ouranos.db")

TABLES = {
    "workers": {
        "id":             "UUID",
        "name":           "CHAR UNIQUE",
        "hostname":       "CHAR",
        "status":         "WORKER_STATUS",
        "current_job_id": "UUID",
        "started_at":     "TIMESTAMP",
    },
    "jobs": {
        "id":                  "UUID",
        "status":              "JOB_STATUS",
        "input_path":          "CHAR",
        "workspace_path":      "CHAR",
        "created_at":          "TIMESTAMP",
        "started_at":          "TIMESTAMP",
        "finished_at":         "TIMESTAMP",
        "output_path":         "CHAR",
        "log_path":            "CHAR",
        "error_message":       "TEXT",
        "username":            "CHAR",
        "worker_id":           "UUID",
        "blender_command":     "TEXT",
        "blender_log_path":    "CHAR",
        "blender_return_code": "INT",
    }
}

WORKERS = ["Greu", "Dreu"]

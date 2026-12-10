from pathlib import Path


DB_PATH = Path(__file__).parents[3].joinpath("workspace", "ouranos.db")

TABLES = {
    "workers": {
        "id":             "UUID",
        "name":           "CHAR",
        "hostname":       "CHAR",
        "status":         "WORKER_STATUS",
        "current_job_id": "UUID",
        "started_at":     "TIMESTAMP",
        "last_heartbeat": "TIMESTAMP",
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

WORKERS = ["Greu"]

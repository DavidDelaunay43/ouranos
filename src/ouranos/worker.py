import argparse
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
import json
import uuid
import sys
import time

__all__  = ["Status", "Worker"]


class Status(Enum):

    IDLE    = "idle"
    BUSY    = "busy"
    OFFLINE = "offline"


@dataclass
class Worker:
    id: uuid.UUID
    name: str
    hostname: str
    status: Status
    current_job_id: uuid.UUID | None
    started_at: datetime


def _send_json(data: dict):
    print(json.dumps(data), flush=True)


def _get_json():
    if not (line := sys.stdin.readline()):
        return {}
    return json.loads(line)


def main():

    parser = argparse.ArgumentParser()
    parser.add_argument("--name")
    args = parser.parse_args()

    worker_name = args.name

    _send_json({"type": "worker_ready", "name": worker_name})

    while True:

        message = _get_json()
        if message.get("type") == "shutdown":
            _send_json({"type": "worker_stopped", "name": worker_name})
            break


if __name__ == "__main__":

    main()

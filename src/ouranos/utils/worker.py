from dataclasses import dataclass
from datetime import datetime
from enum import Enum

__all__  = ["Status", "Worker"]


class Status(Enum):

    IDLE    = "idle"
    BUSY    = "busy"
    OFFLINE = "offline"


@dataclass
class Worker:
    id: str
    name: str
    hostname: str
    status: Status
    current_job_id: str
    started_at: datetime

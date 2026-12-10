from dataclasses import dataclass
from datetime import datetime
from enum import Enum
import uuid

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
    last_heartbeat: datetime

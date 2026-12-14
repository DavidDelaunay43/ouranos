from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import uuid


class Status(Enum):

    IDLE    = "idle"
    BUSY    = "busy"
    OFFLINE = "offline"


@dataclass
class Worker:
    
    id: uuid.UUID = field(metadata={"sql_type": "UUID PRIMARY KEY"})
    name: str = field(metadata={"sql_type": "CHAR UNIQUE"})
    hostname: str
    status: Status
    current_job_id: uuid.UUID | None
    started_at: datetime

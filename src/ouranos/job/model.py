from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import uuid


class Status(Enum):

    QUEUED     = "queued"
    PREPARING  = "preparing"
    RENDERING  = "rendering"
    COLLECTING = "collecting"
    COMPLETED  = "completed"
    FAILED     = "failed"


@dataclass
class Job:

    id: uuid.UUID = field(metadata={"sql_type": "UUID PRIMARY KEY"})
    status: Status
    input_path: str
    workspace_path: str
    created_at: datetime
    started_at: datetime
    finished_at: datetime
    output_path: str
    log_path: str
    error_message: str
    username: str
    worker_id: uuid.UUID | None
    blender_command: str
    blender_log_path: str
    blender_return_code: int

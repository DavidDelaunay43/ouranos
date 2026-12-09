from enum import Enum

__all__  = ["Status", "Worker"]


class Status(Enum):

    IDLE    = "idle"
    BUSY    = "busy"
    OFFLINE = "offline"


class Worker(object):

    def __init__(self):

        self._status = Status.IDLE

    def status(self):
        return self._status

    def set_idle(self):
        self._set_status(Status.IDLE)

    def set_busy(self):
        self._set_status(Status.BUSY)

    def set_offline(self):
        self._set_status(Status.OFFLINE)

    def _set_status(self, status: Status):
        self._status = status

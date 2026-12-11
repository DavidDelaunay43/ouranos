import json
from pathlib import Path
import subprocess
import sys
import threading

from .utils import data, config
from . import worker

_WORKER_COLUMNS = list(config.TABLES["workers"])


def _send_data_to_process(process: subprocess.Popen, data: dict):
    process.stdin.write(f"{json.dumps(data)}\n")
    process.stdin.flush()


class Coordinator(object):

    def __init__(self, db_path: Path, launch_workers: bool = False):

        self._db_path = db_path
        self._worker_processes = {}
        self._worker_threads   = {}

        self.register_workers()
        if launch_workers:
            self.launch_workers()

    def shutdown(self):

        for process in self._worker_processes.values():
            _send_data_to_process(process, {"type":"shutdown"})

        for process in self._worker_processes.values():
            process.wait()

        for thread in self._worker_threads.values():
            thread.join()

        for process in self._worker_processes.values():
            process.stdin.close()
            process.stdout.close()

    def workers(self):

        with data.connection(self._db_path) as c:
            cursor = c.cursor()
            cursor.execute(f"SELECT {', '.join(_WORKER_COLUMNS)} FROM workers")
            result = cursor.fetchall()

        return [
            worker.Worker(**dict(zip(_WORKER_COLUMNS, row)))
            for row in result
        ]

    def register_workers(self):

        data.register_workers(self._db_path, config.WORKERS)

    def launch_workers(self):

        for worker_name in config.WORKERS:

            worker_process = subprocess.Popen(
                [sys.executable, "-m", "ouranos.worker", "--name", worker_name],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                text=True,
                bufsize=1,
            )
            self._worker_processes[worker_name] = worker_process

            thread = threading.Thread(
                target = self._listen_worker,
                args   = (worker_name, worker_process),
                daemon = True
            )
            thread.start()
            self._worker_threads[worker_name] = thread


    def _listen_worker(self, worker_name: str, process: subprocess.Popen):

        for line in process.stdout:
            message = json.loads(line)

            if message.get("type") == "worker_ready":
                data.update(
                    self._db_path, "workers",
                    set_name = "status",
                    set_value = worker.Status.IDLE,
                    where_name = "name",
                    where_value = worker_name
                )
            elif message.get("type") == "worker_stopped":
                data.update(
                    self._db_path, "workers",
                    set_name = "status",
                    set_value = worker.Status.OFFLINE,
                    where_name = "name",
                    where_value = worker_name
                )

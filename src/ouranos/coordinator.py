from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys
import threading

from .utils import data, config
from .worker import model as w_model

_WORKER_COLUMNS = list(config.TABLES["workers"])

__all__ = ["Coordinator"]


class Coordinator(object):

    _STATUS_MAPPING = {
        "worker_ready":   w_model.Status.IDLE,
        "worker_stopped": w_model.Status.OFFLINE
    }

    def __init__(self, db_path: Path, launch_workers: bool = False):

        self._db_path = db_path
        self._worker_processes: dict[str, subprocess.Popen] = {}
        self._worker_threads:   dict[str, threading.Thread] = {}

        self.register_workers()
        if launch_workers:
            self.launch_workers()

    def shutdown(self):

        self.stop_workers()

    def workers(self):

        return [
            w_model.Worker(**dict(zip(_WORKER_COLUMNS, row)))
            for row in data.get_workers(self._db_path)
        ]

    def register_workers(self):

        data.register_workers(self._db_path, config.WORKERS)
        for worker in config.WORKERS:
            data.update_worker_status(self._db_path, worker, w_model.Status.OFFLINE)

    def launch_worker(self, worker_name: str):

        if worker_name in self._worker_processes:
            process = self._worker_processes.get(worker_name)
            if process.poll() is None:
                print(f"{worker_name} worker already running. Skipped.")
                return

        worker_process = subprocess.Popen(
            [sys.executable, "-m", "ouranos.worker.process", "--name", worker_name],
            stdin   = subprocess.PIPE,
            stdout  = subprocess.PIPE,
            text    = True,
            bufsize = 1
        )
        self._worker_processes[worker_name] = worker_process

        thread = threading.Thread(
            target = self._listen_worker,
            args   = (worker_name, worker_process),
            daemon = True
        )
        thread.start()
        self._worker_threads[worker_name] = thread

        data.update_worker_started_at(self._db_path, worker_name, datetime.now(timezone.utc))
        print(f"Worker {worker_name} launched.")

    def launch_workers(self):

        for worker_name in config.WORKERS:
            self.launch_worker(worker_name)

    def stop_worker(self, worker_name: str):

        if not (process := self._worker_processes.pop(worker_name, None)):
            print(f"{worker_name} worker already offline. Skipped.")
            return
        thread = self._worker_threads.pop(worker_name)

        # Closing stdin sends EOF to the worker, which then exits.
        process.stdin.close()
        _stop_process(process)
        thread.join()
        process.stdout.close()

        print(f"Worker {worker_name} stopped.")

    def stop_workers(self):

        for worker_name in list(self._worker_processes):
            self.stop_worker(worker_name)

    def _listen_worker(self, worker_name: str, process: subprocess.Popen):

        for line in process.stdout:
            message = json.loads(line)
            worker_info = message.get("type")
            if worker_info in self._STATUS_MAPPING:
                data.update_worker_status(
                    self._db_path, worker_name, self._STATUS_MAPPING[worker_info]
                )

        # EOF on stdout: the process has ended (shutdown, terminate, kill or crash).
        data.update_worker_status(self._db_path, worker_name, w_model.Status.OFFLINE)


def _send_data_to_process(process: subprocess.Popen, data_: dict):
    process.stdin.write(f"{json.dumps(data_)}\n")
    process.stdin.flush()


def _stop_process(process: subprocess.Popen):
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()

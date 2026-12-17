import json
import platform
import subprocess
import sys
import uuid
from datetime import UTC, datetime

from ouranos.worker import model as w_model


def test_worker_dataclass():

    worker_id = uuid.uuid4()
    hostname = platform.node()
    current_time = datetime.now(UTC)

    worker = w_model.Worker(
        id=worker_id,
        name="Greu",
        hostname=hostname,
        status=w_model.Status.OFFLINE,
        current_job_id=None,
        started_at=current_time,
    )

    assert worker.id == worker_id
    assert worker.name == "Greu"
    assert worker.hostname == hostname
    assert worker.status == w_model.Status.OFFLINE
    assert worker.current_job_id is None
    assert worker.started_at == current_time


def test_worker_process_shutdown():

    worker_name = "Greu"
    input_ = {"type": "shutdown"}

    messages, returncode = _run_worker(worker_name, input_=f"{json.dumps(input_)}\n")

    assert messages == [
        {"type": "worker_ready", "name": worker_name},
        {"type": "worker_stopped", "name": worker_name},
    ]
    assert returncode == 0


def test_worker_process_stdin_eof():

    worker_name = "Greu"

    messages, returncode = _run_worker(worker_name)

    assert messages == [{"type": "worker_ready", "name": worker_name}]
    assert returncode == 0


def test_worker_process_unknwon_message():

    worker_name = "Greu"
    input_ = {"type": "wrong_message"}

    messages, returncode = _run_worker(worker_name, input_=f"{json.dumps(input_)}\n")

    assert messages == [{"type": "worker_ready", "name": worker_name}]
    assert returncode == 0


def test_worker_process_invalid_json():

    worker_name = "Greu"
    input_ = "{invalid_json}"

    messages, returncode = _run_worker(worker_name, input_=f"{input_}\n")

    assert messages == [{"type": "worker_ready", "name": worker_name}]
    assert returncode == 0


def _run_worker(worker_name: str, input_: str = ""):

    with subprocess.Popen(
        [sys.executable, "-m", "ouranos.worker.process", "--name", worker_name],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
    ) as process:
        stdout, _ = process.communicate(input=input_, timeout=5)
    return [json.loads(line) for line in stdout.splitlines()], process.returncode

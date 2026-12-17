import time

from ouranos.utils import config
from ouranos.worker import model as w_model


def test_coordinator_init_registers_workers_offline(coordinator):

    workers = coordinator.workers()

    assert {w.name: w.status for w in workers} == {
        name: w_model.Status.OFFLINE for name in config.WORKERS
    }


def test_launch_workers(coordinator):

    expected = {name: w_model.Status.IDLE for name in config.WORKERS}

    coordinator.launch_workers()
    statuses = _wait_for_workers_status(coordinator, expected)

    assert statuses == expected


def test_launch_one_worker(coordinator):

    worker_name = "Greu"
    expected = {name: w_model.Status.OFFLINE for name in config.WORKERS}
    expected[worker_name] = w_model.Status.IDLE

    coordinator.launch_worker(worker_name)
    statuses = _wait_for_workers_status(coordinator, expected)

    assert statuses == expected


def test_stop_workers(coordinator):

    all_idle = {name: w_model.Status.IDLE for name in config.WORKERS}
    expected = {name: w_model.Status.OFFLINE for name in config.WORKERS}
    coordinator.launch_workers()
    _wait_for_workers_status(coordinator, all_idle)

    coordinator.stop_workers()
    statuses = _wait_for_workers_status(coordinator, expected)

    assert statuses == expected


def test_stop_one_worker(coordinator):

    worker_name = "Greu"
    all_idle = {name: w_model.Status.IDLE for name in config.WORKERS}
    expected = {**all_idle, worker_name: w_model.Status.OFFLINE}
    coordinator.launch_workers()
    _wait_for_workers_status(coordinator, all_idle)

    coordinator.stop_worker(worker_name)
    statuses = _wait_for_workers_status(coordinator, expected)

    assert statuses == expected


def _wait_for_workers_status(
    coordinator,
    expected: dict[str, w_model.Status],
    timeout: float = 5.0,
    interval: float = 0.05,
):

    deadline = time.monotonic() + timeout
    while True:
        statuses = {w.name: w.status for w in coordinator.workers()}
        if statuses == expected or time.monotonic() >= deadline:
            return statuses
        time.sleep(interval)

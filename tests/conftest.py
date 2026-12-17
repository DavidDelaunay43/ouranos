import pytest

from ouranos.coordinator import Coordinator
from ouranos.utils import data


@pytest.fixture
def db_path(tmp_path):
    path = tmp_path / "test.db"
    data.init_db(path)
    return path


@pytest.fixture
def coordinator(db_path):
    coordinator = Coordinator(db_path)
    yield coordinator
    coordinator.shutdown()

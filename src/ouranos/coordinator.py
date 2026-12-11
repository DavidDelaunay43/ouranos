from pathlib import Path

from .utils import data, config
from . import worker

_WORKER_COLUMNS = list(config.TABLES["workers"])


class Coordinator(object):

    def __init__(self, db_path: Path):

        self._db_path = db_path

        self.register_workers()

    def workers(self):

        with data.connection(self._db_path) as c:
            cursor = c.cursor()
            cursor.execute(f"SELECT {', '.join(_WORKER_COLUMNS)} FROM workers")
            result = cursor.fetchall()

        return [
            # worker.Worker(*worker_data)
            worker.Worker(**dict(zip(_WORKER_COLUMNS, row)))
            for row in result
        ]

    # def jobs(self):

    #     with data.connection(self._db_path) as c:
    #         # c.row_factory = sqlite3.Row
    #         cursor = c.cursor()
    #         cursor.execute("SELECT * FROM jobs")
    #         result = cursor.fetchall()
        
    #     return result

    def register_workers(self):

        data.register_workers(self._db_path, config.WORKERS)

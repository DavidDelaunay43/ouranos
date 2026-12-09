from . import data, worker


class Coordinator(object):

    def __init__(self, db_path: str):

        self._db_path = db_path

    def workers(self):

        with data.connection(self._db_path) as c:
            cursor = c.cursor()
            cursor.execute("SELECT * FROM workers")
            result = cursor.fetchall()

        return [
            worker.Worker(*data)
            for data in result
        ]

    # def jobs(self):

    #     with data.connection(self._db_path) as c:
    #         # c.row_factory = sqlite3.Row
    #         cursor = c.cursor()
    #         cursor.execute("SELECT * FROM jobs")
    #         result = cursor.fetchall()
        
    #     return result

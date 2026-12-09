from .utils import (
    cli,
    config,
    coordinator,
    data,
)


def main():

    data.init_db(db_path=config.DB_PATH)

    coordinator_ = coordinator.Coordinator(
        db_path=config.DB_PATH
    )

    cli.OuranosShell(coordinator_).cmdloop()

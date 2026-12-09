from .utils import (
    cli,
    config,
    coordinator,
    data,
)


def main():

    coordinator_ = coordinator.Coordinator(
        data.init_db(config.DB_PATH)
    )
    cli.OuranosShell(coordinator_).cmdloop()

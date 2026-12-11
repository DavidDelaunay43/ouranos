import argparse

from .utils import config, data
from . import cli, coordinator


def main():

    parser = argparse.ArgumentParser()
    parser.add_argument("--launch-workers", action="store_true")
    args = parser.parse_args()

    data.init_db(db_path=config.DB_PATH)

    coordinator_ = coordinator.Coordinator(
        db_path=config.DB_PATH, launch_workers=(True if args.launch_workers else False)
    )

    try:
        cli.OuranosShell(coordinator_).cmdloop()
    finally:
        coordinator_.shutdown()

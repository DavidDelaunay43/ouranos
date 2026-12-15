import argparse

from . import cli, coordinator
from .utils import config, data


def main():

    parser = argparse.ArgumentParser()
    parser.add_argument("--launch-workers", action="store_true")
    args = parser.parse_args()

    data.init_db(db_path=config.DB_PATH)

    coordinator_ = coordinator.Coordinator(
        db_path=config.DB_PATH, launch_workers=(bool(args.launch_workers))
    )

    try:
        cli.OuranosShell(coordinator_).cmdloop()
    finally:
        coordinator_.shutdown()

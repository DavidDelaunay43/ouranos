import argparse
from . import _utils


def main():

    parser = argparse.ArgumentParser()
    parser.add_argument("--name")
    args = parser.parse_args()

    worker_name = args.name

    _utils.send_json({"type": "worker_ready", "name": worker_name})

    while True:

        if not (message := _utils.get_json()):
            # EOF on stdin: the coordinator is gone.
            break
        if message.get("type") == "shutdown":
            _utils.send_json({"type": "worker_stopped", "name": worker_name})
            break


if __name__ == "__main__":

    main()

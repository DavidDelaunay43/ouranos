import json
import sys


def send_json(data: dict):
    print(json.dumps(data), flush=True)


def get_json():
    if not (line := sys.stdin.readline()):
        return {}
    return json.loads(line)

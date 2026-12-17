import json
import sys


def send_json(data: dict):
    print(json.dumps(data), flush=True)


def get_json():
    if not (line := sys.stdin.readline()):
        return None
    elif not isinstance(line, str) or not line.strip():
        return {}
    try:
        data = json.loads(line)
        if not isinstance(data, dict):
            data = {}
    except json.decoder.JSONDecodeError:
        data = {}
    return data

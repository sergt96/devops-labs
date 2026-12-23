import logging
import socket
from pathlib import Path

import yaml

target = yaml.safe_load(Path("target.yaml").read_text())
host = target["host"]
port = target ["port"]

try:

    with socket.create_connection((host, port), timeout=5):
        print(f"TCP OK: {host}:{port}")
except OSError as error:
    logging.error("TCP check failed: %s", error)
    raise SystemExit(1)

import argparse
import json
import logging
from pathlib import Path

parser = argparse.ArgumentParser()

parser.add_argument("file", type=Path)

path = parser.parse_args().file


if not path.is_file():
    logging.getLogger(__name__).error("File not found: %s", path)

    raise SystemExit(1)


print(json.dumps({"file": str(path), "bytes": path.stat().st_size}))

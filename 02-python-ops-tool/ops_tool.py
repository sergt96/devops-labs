import argparse

import json

import socket

from datetime import datetime, timezone

from pathlib import Path

from tempfile import TemporaryDirectory

from time import perf_counter

 

import requests

import yaml

 

 

def check_http(url, timeout):

    for attempt in range(2):

        try:

            with requests.get(url, timeout=timeout, stream=True) as response:

                response.raise_for_status()

                return response.status_code

        except (requests.Timeout, requests.ConnectionError):

            if attempt == 1:

                raise

 

 

def check_tcp(host, port, timeout):

    with socket.create_connection((host, port), timeout=timeout):

        return "Connected"

 

 

def check_log(filename):

    lines = Path(filename).read_text(encoding="utf-8").splitlines()

    for line in lines:

        if line.strip() and line.split()[0] not in ("INFO", "WARN", "ERROR"):

            raise ValueError(f"Invalid log line: {line}")

        if line.startswith("ERROR "):

            raise ValueError(line)

    return len(lines)

 

 

def run_check(kind, target, check, *args):

    start = perf_counter()

    result = {"check": kind, "target": target}

    try:

        result.update(status="OK", detail=check(*args), error=None)

    except (OSError, ValueError, requests.RequestException) as error:

        result.update(status="FAIL", error=str(error))

    result["latency_ms"] = round((perf_counter() - start) * 1000, 2)

    return result

 

 

def main():

    parser = argparse.ArgumentParser()

    parser.add_argument("--config", type=Path, required=True)

    parser.add_argument("--out", type=Path, required=True)

    args = parser.parse_args()

    cfg = yaml.safe_load(args.config.read_text(encoding="utf-8"))

 

    url = cfg["url"]

    host, port = cfg["host"], cfg["port"]

    log = cfg["log"]

    checks = [

        run_check("http", url, check_http, url, cfg["http_timeout"]),

        run_check("tcp", f"{host}:{port}", check_tcp, host, port, cfg["tcp_timeout"]),

        run_check("log", log, check_log, log),

    ]

 

    report = {"timestamp": datetime.now(timezone.utc).isoformat(), "checks": checks}

    with TemporaryDirectory(dir=args.out.parent) as folder:

        temp = Path(folder) / "report.json"

        temp.write_text(json.dumps(report, indent=2), encoding="utf-8")

        temp.replace(args.out)

 

    print(f"Saved {args.out}")

    return int(any(check["status"] == "FAIL" for check in checks))

 

 

if __name__ == "__main__":

    raise SystemExit(main())

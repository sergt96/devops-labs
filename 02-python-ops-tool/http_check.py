import argparse
import logging

import requests


def check_url(url: str) -> int:

    response = requests.get(url, timeout=5)

    response.raise_for_status()

    return response.status_code


parser = argparse.ArgumentParser()

parser.add_argument("url")

args = parser.parse_args()


try:
    print(check_url(args.url))

except requests.RequestException as error:
    logging.getLogger(__name__).error("HTTP check failed: %s", error)

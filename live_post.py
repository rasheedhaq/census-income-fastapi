"""POST one Census record to the DEPLOYED API and print status and result.

Usage:
    python live_post.py --url https://census-income-fastapi-03fz.onrender.com
    export LIVE_API_URL=https://census-income-fastapi-03fz.onrender.com
    python live_post.py
"""

import argparse
import os
import sys
from urllib.parse import urlparse

import requests

SAMPLE = {
    "age": 52,
    "workclass": "Self-emp-inc",
    "fnlgt": 287927,
    "education": "HS-grad",
    "education-num": 9,
    "marital-status": "Married-civ-spouse",
    "occupation": "Exec-managerial",
    "relationship": "Wife",
    "race": "White",
    "sex": "Female",
    "capital-gain": 15024,
    "capital-loss": 0,
    "hours-per-week": 40,
    "native-country": "United-States",
}
LOCAL_HOSTS = {"localhost", "127.0.0.1", "0.0.0.0", "::1"}


def parse_args() -> argparse.Namespace:
    """Parse command-line options."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--url",
        default=os.environ.get("LIVE_API_URL"),
        help="Base URL of the deployed API (or set LIVE_API_URL)",
    )
    parser.add_argument("--timeout", type=float, default=60.0,
                        help="Request timeout in seconds (default: 60)")
    return parser.parse_args()


def main() -> int:
    """POST the sample to <url>/predict; return 0 only on a valid result."""
    args = parse_args()
    if not args.url:
        print("ERROR: pass --url or set LIVE_API_URL to the deployed API.")
        return 2
    parsed = urlparse(args.url)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        print(f"ERROR: invalid URL: {args.url}")
        return 2
    if parsed.hostname in LOCAL_HOSTS:
        print("ERROR: this script must query the live deployed API, "
              "not a local server.")
        return 2

    url = f"{args.url.rstrip('/')}/predict"
    response = requests.post(url, json=SAMPLE, timeout=args.timeout)
    print(f"POST {url}")
    print(f"Status code: {response.status_code}")
    try:
        result = response.json()
    except ValueError:
        result = response.text
    print(f"Result: {result}")
    if response.status_code != 200 or not isinstance(result, dict) \
            or result.get("prediction") not in ("<=50K", ">50K"):
        return 1
    print(f"Model inference: {result['prediction']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

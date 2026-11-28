"""Call the running Census income API over real HTTP using requests."""

import argparse
import json
import sys

import requests

VALID_PREDICTIONS = {"<=50K", ">50K"}

SAMPLES = {
    "high-income example": {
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
    },
    "low-income example": {
        "age": 23,
        "workclass": "Private",
        "fnlgt": 287927,
        "education": "11th",
        "education-num": 7,
        "marital-status": "Never-married",
        "occupation": "Handlers-cleaners",
        "relationship": "Own-child",
        "race": "White",
        "sex": "Male",
        "capital-gain": 0,
        "capital-loss": 0,
        "hours-per-week": 20,
        "native-country": "United-States",
    },
}


def parse_args() -> argparse.Namespace:
    """Parse command-line options."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--base-url",
        default="http://127.0.0.1:8000",
        help="API base URL (default: http://127.0.0.1:8000)",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=10.0,
        help="Per-request timeout in seconds (default: 10)",
    )
    return parser.parse_args()


def show(method: str, url: str, response: requests.Response) -> None:
    """Print the request line, HTTP status and response body."""
    print(f"{method} {url}")
    print(f"Status: {response.status_code}")
    print(f"Body: {response.text}")


def run(base_url: str, timeout: float) -> int:
    """Call GET / and POST /predict; return 0 only if all results are OK."""
    base_url = base_url.rstrip("/")
    ok = True

    url = f"{base_url}/"
    response = requests.get(url, timeout=timeout)
    show("GET", url, response)
    if response.status_code != 200 or "message" not in response.json():
        print("ERROR: unexpected GET / response")
        ok = False

    url = f"{base_url}/predict"
    for name, payload in SAMPLES.items():
        print()
        print(f"Payload ({name}): {json.dumps(payload)}")
        response = requests.post(url, json=payload, timeout=timeout)
        show("POST", url, response)
        prediction = None
        if response.status_code == 200:
            prediction = response.json().get("prediction")
        print(f"Prediction: {prediction}")
        if prediction not in VALID_PREDICTIONS:
            print("ERROR: unexpected POST /predict response")
            ok = False

    return 0 if ok else 1


def main() -> int:
    """Entry point."""
    args = parse_args()
    try:
        return run(args.base_url, args.timeout)
    except (requests.RequestException, ValueError) as exc:
        print(f"ERROR: request to {args.base_url} failed: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())

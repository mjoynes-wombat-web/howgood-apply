#!/usr/bin/env python3
"""Submit a signed job application to HowGood's apply API.

Docs: https://howgood-apply-api.howgood.workers.dev/how-to/
Run with --help to see the options, or --dry-run to preview without sending.
"""

import argparse
import hashlib
import hmac
import json
import sys
import urllib.error
import urllib.request
from typing import Final

ENDPOINT: Final = "https://howgood-apply-api.howgood.workers.dev/apply"

# Not private: HowGood publishes this key in the docs linked above.
SIGNING_KEY: Final = "hg2026_python_engineer@!"


def parse_args() -> argparse.Namespace:
    """Read the application from the command line.

    Apart from dry_run, each argument is stored under its API field name.
    """
    parser = argparse.ArgumentParser(description="Apply to HowGood through its API.")
    parser.add_argument("--name", required=True, help="full name")
    parser.add_argument("--email", required=True, help="contact email")
    parser.add_argument("--resume", required=True, help="resume URL")
    parser.add_argument("--location", required=True, help="city and country")
    parser.add_argument("--linkedin", required=True, help="LinkedIn profile URL")
    parser.add_argument(
        "--code-link", dest="codeLink", required=True, help="URL of this code"
    )
    parser.add_argument(
        "--years-python", dest="yearsPython", type=int, help="years of Python"
    )
    parser.add_argument(
        "--years-django", dest="yearsDjango", type=int, help="years of Django"
    )
    parser.add_argument("--repos", help="URL of other repos or a portfolio")
    parser.add_argument("--notes", help="anything else to tell HowGood")
    parser.add_argument(
        "--dry-run", action="store_true", help="print the request without sending it"
    )
    return parser.parse_args()


def sign(body: bytes) -> str:
    """Return the hex-encoded HMAC-SHA256 of the request body."""
    return hmac.new(SIGNING_KEY.encode(), body, hashlib.sha256).hexdigest()


def submit(body: bytes, signature: str) -> tuple[int, str]:
    """POST the signed body and return the response's status code and text."""
    request = urllib.request.Request(
        ENDPOINT,
        data=body,
        headers={
            "Content-Type": "application/json",
            "X-HMAC-Signature": signature,
            # The API's host rejects urllib's default User-Agent with a 403.
            "User-Agent": "howgood-apply/1.0",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.status, response.read().decode()
    except urllib.error.HTTPError as error:
        # The body of an error response describes what went wrong.
        return error.code, error.read().decode()


def main() -> int:
    """Build, sign and send the application, and return the exit code."""
    fields = vars(parse_args())
    dry_run: bool = fields.pop("dry_run")

    # Leave out optional fields that were not given.
    payload: dict[str, str | int] = {
        field: value for field, value in fields.items() if value is not None
    }

    # Sign the exact bytes that are sent, or the signature will not match.
    body = json.dumps(payload).encode()
    signature = sign(body)

    if dry_run:
        print(body.decode())
        print(f"X-HMAC-Signature: {signature}")
        return 0

    try:
        status, text = submit(body, signature)
    except OSError as error:  # Covers connection failures and timeouts.
        print(f"No response; it may still have arrived: {error}", file=sys.stderr)
        return 1

    print(status, text)
    return 0 if status == 201 else 1


if __name__ == "__main__":
    sys.exit(main())

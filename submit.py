#!/usr/bin/env python3
"""Submit job application payload to b12.io."""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import sys
from datetime import datetime, timezone

import requests

SUBMISSION_URL = "https://b12.io/apply/submission"
REQUEST_TIMEOUT_SECONDS = 30
DEFAULT_SIGNING_SECRET = "hello-there-from-b12"


def utc_timestamp_iso8601() -> str:
    """Return current UTC time as ISO 8601 with Z suffix."""
    return (
        datetime.now(timezone.utc)
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z")
    )


def required_env(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        print(f"Error: missing required environment variable: {name}", file=sys.stderr)
        sys.exit(1)
    return value


def build_payload() -> dict[str, str]:
    return {
        "timestamp": utc_timestamp_iso8601(),
        "name": required_env("APPLICANT_NAME"),
        "email": required_env("APPLICANT_EMAIL"),
        "resume_link": required_env("RESUME_LINK"),
        "repository_link": required_env("REPOSITORY_LINK"),
        "action_run_link": required_env("ACTION_RUN_LINK"),
    }


def signing_secret() -> bytes:
    secret = os.environ.get("SIGNING_SECRET", DEFAULT_SIGNING_SECRET).strip()
    if not secret:
        print("Error: SIGNING_SECRET must not be empty", file=sys.stderr)
        sys.exit(1)
    return secret.encode("utf-8")


def canonical_json_body(payload: dict[str, str]) -> bytes:
    """Compact JSON with alphabetically sorted keys (UTF-8)."""
    return json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")


def signature_header(body: bytes, secret: bytes) -> str:
    digest = hmac.new(secret, body, hashlib.sha256).hexdigest()
    return f"sha256={digest}"


def submit(body: bytes, secret: bytes) -> requests.Response:
    return requests.post(
        SUBMISSION_URL,
        data=body,
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
            "X-Signature-256": signature_header(body, secret),
        },
        timeout=REQUEST_TIMEOUT_SECONDS,
    )


def main() -> None:
    payload = build_payload()
    body = canonical_json_body(payload)
    secret = signing_secret()

    print("Submitting application...")
    print(f"  Repository: {payload['repository_link']}")
    print(f"  Actions run: {payload['action_run_link']}")
    print(f"  Timestamp:   {payload['timestamp']}")

    try:
        response = submit(body, secret)
        response.raise_for_status()
    except requests.exceptions.HTTPError as exc:
        status = exc.response.status_code if exc.response is not None else "unknown"
        error_body = exc.response.text if exc.response is not None else ""
        print(f"Failure: HTTP {status}", file=sys.stderr)
        if error_body:
            print(f"Response body: {error_body}", file=sys.stderr)
        sys.exit(1)
    except requests.exceptions.RequestException as exc:
        print(f"Failure: request error — {exc}", file=sys.stderr)
        sys.exit(1)

    try:
        result = response.json()
    except ValueError:
        print(f"Success: submission accepted (HTTP {response.status_code}).")
        return

    if result.get("success"):
        receipt = result.get("receipt", "")
        print(f"Success: submission accepted (HTTP {response.status_code}).")
        if receipt:
            print(f"Receipt: {receipt}")
    else:
        print(f"Failure: unexpected response: {result}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

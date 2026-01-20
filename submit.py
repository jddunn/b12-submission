#!/usr/bin/env python3
"""B12 job application submission script."""

import hashlib
import hmac
import json
import sys
from datetime import datetime, timezone
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

# Configuration
SUBMIT_URL = "https://b12.io/apply/submission"
SIGNING_SECRET = "hello-there-from-b12"

# Your details
NAME = "Johnny Dunn"
EMAIL = "johnnyddunn@gmail.com"
RESUME_LINK = "https://johnny.mov/Johnny_Dunn_Resume_2025.pdf"


def create_payload(repository_link: str, action_run_link: str) -> bytes:
    """Create the JSON payload with sorted keys and compact format."""
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.") + \
                f"{datetime.now(timezone.utc).microsecond // 1000:03d}Z"

    payload = {
        "action_run_link": action_run_link,
        "email": EMAIL,
        "name": NAME,
        "repository_link": repository_link,
        "resume_link": RESUME_LINK,
        "timestamp": timestamp,
    }

    # Sort keys alphabetically, compact separators, UTF-8 encoded
    return json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")


def create_signature(payload: bytes) -> str:
    """Create HMAC-SHA256 signature of the payload."""
    digest = hmac.new(
        SIGNING_SECRET.encode("utf-8"),
        payload,
        hashlib.sha256
    ).hexdigest()
    return f"sha256={digest}"


def submit(repository_link: str, action_run_link: str) -> None:
    """Submit the application to B12."""
    payload = create_payload(repository_link, action_run_link)
    signature = create_signature(payload)

    print(f"Payload: {payload.decode('utf-8')}")
    print(f"Signature: {signature}")
    print(f"Submitting to {SUBMIT_URL}...")

    request = Request(
        SUBMIT_URL,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "X-Signature-256": signature,
        },
        method="POST"
    )

    try:
        with urlopen(request) as response:
            result = json.loads(response.read().decode("utf-8"))
            print(f"Response: {result}")
            if result.get("success"):
                print(f"\n{'=' * 50}")
                print(f"SUCCESS! Your receipt: {result.get('receipt')}")
                print(f"{'=' * 50}\n")
            else:
                print("Submission failed - unexpected response")
                sys.exit(1)
    except HTTPError as e:
        print(f"HTTP Error {e.code}: {e.reason}")
        print(f"Response body: {e.read().decode('utf-8')}")
        sys.exit(1)
    except URLError as e:
        print(f"URL Error: {e.reason}")
        sys.exit(1)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} <repository_link> <action_run_link>")
        sys.exit(1)

    submit(sys.argv[1], sys.argv[2])

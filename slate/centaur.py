"""Minimal client for Centaur's workflow HTTP API."""
import json
import os
import re
import time
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from .core import digest


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def api(path, payload=None):
    base = os.environ["CENTAUR_API_URL"].rstrip("/")
    parsed = urlsplit(base)
    if not parsed.hostname or parsed.username or parsed.query or parsed.fragment:
        raise ValueError("invalid Centaur endpoint")
    if parsed.scheme != "https" and not (
        parsed.scheme == "http" and parsed.hostname in ("127.0.0.1", "::1", "localhost")
    ):
        raise ValueError("use HTTPS or a loopback port forward")
    data = None if payload is None else json.dumps(payload, allow_nan=False).encode()
    headers = {"Content-Type": "application/json",
               "Authorization": "Bearer " + os.environ["CENTAUR_API_TOKEN"]}
    request = Request(base + "/api/workflows/" + path, data=data, headers=headers)
    try:
        with build_opener(NoRedirect).open(request, timeout=30) as response:
            return json.load(response)
    except HTTPError as exc:
        raise RuntimeError(f"Centaur {path} returned HTTP {exc.code}") from None


def start(params):
    request = {"workflow_name": "slate_cycle", "input": params,
               "max_attempts": 1}
    request["idempotency_key"] = "slate-" + digest(request)
    return api("runs", request)["run_id"]


def get_run(run_id):
    if not re.fullmatch(r"[A-Za-z0-9_-]+", run_id):
        raise ValueError("invalid run id")
    return api("runs/" + run_id)["run"]


def wait(run_id, seconds=300):
    deadline = time.monotonic() + seconds
    while True:
        run = get_run(run_id)
        status = run["status"]
        if status == "completed":
            return run["result"]["output"]
        if status in ("failed", "cancelled", "canceled"):
            raise RuntimeError(f"Centaur run {run_id} {status}. Inspect it in Centaur.")
        if time.monotonic() >= deadline:
            raise TimeoutError(f"Run {run_id} is still {status}. Retry the same command.")
        time.sleep(2)


def observe(run_id, sample):
    run = get_run(run_id)
    if run["status"] not in ("completed", "failed", "cancelled", "canceled"):
        api("events", {"event_type": "slate.observed", "correlation_id": run_id,
                       "payload": sample})
    return wait(run_id)

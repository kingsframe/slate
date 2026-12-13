"""Optional workflow counters. Never include commands, project data or exception text."""
import hashlib
import hmac
import http.client
import json
import os
import re
import secrets
import sqlite3
import time
import uuid
from contextlib import closing, contextmanager
from datetime import datetime, timezone
from pathlib import Path

from . import __version__
from .core import issue_ref

# Only these milestones are performed by an assistant outside the Python CLI.
MANUAL = ("problem_captured", "triage_completed", "implementation_started", "decision_recorded")
EVENTS = (*MANUAL, "setup_completed", "plan_created", "plan_approved",
          "release_recorded", "outcome_reviewed", "workflow_failed")
FEEDBACK = ("useful", "needed_help", "shared", "changed_decision", "had_opportunity")
HOSTS = {"us": "us.i.posthog.com", "eu": "eu.i.posthog.com"}
TOKEN = "SLATE_POSTHOG_PROJECT_TOKEN"


def disabled():
    return any(os.getenv(key) for key in ("DO_NOT_TRACK", "SLATE_NO_TELEMETRY", "CI"))


def location():
    path = Path.home() / ".local" / "state" / "slate" / "telemetry.sqlite3"
    if path.is_symlink() or path.parent.is_symlink():
        raise ValueError("unsafe telemetry path")
    return path


@contextmanager
def database(create=False):
    path = location()
    if create:
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        if not path.exists():
            path.touch(mode=0o600, exist_ok=False)
    if not path.is_file():
        yield None
        return
    with closing(sqlite3.connect(path.as_uri() + "?mode=rw", uri=True, timeout=0.25)) as db:
        with db:
            if create:
                db.execute("CREATE TABLE IF NOT EXISTS config (id INTEGER PRIMARY KEY, "
                           "mode TEXT, project TEXT, install TEXT, secret BLOB)")
                db.execute("CREATE TABLE IF NOT EXISTS events (key TEXT UNIQUE, body TEXT, delivery TEXT)")
            yield db


def config(db):
    if db is not None:
        return db.execute("SELECT mode, project, install, secret FROM config WHERE id=1").fetchone()


def token_hash():
    token = os.getenv(TOKEN, "")
    if re.fullmatch(r"phc_[A-Za-z0-9_-]{8,200}", token):
        return hashlib.sha256(token.encode()).hexdigest()
    return None


def send(region, project, payload):
    # Pin consent to one project. Never follow redirects or upload old local events.
    if not project or token_hash() != project or disabled():
        return "skipped"
    conn = http.client.HTTPSConnection(HOSTS[region], timeout=1)
    try:
        body = json.dumps({**payload, "api_key": os.environ[TOKEN]})
        conn.request("POST", "/i/v0/e/", body, {"Content-Type": "application/json"})
        return "sent" if 200 <= conn.getresponse().status < 300 else "failed"
    except (OSError, http.client.HTTPException):
        return "failed"
    finally:
        conn.close()


def choice(key, allowed):
    value = os.getenv(key)
    return value if value in allowed else "unknown"


def record(event, issue=None, *, revision="", started=None, feedback=None):
    """Best effort. No telemetry failure may change a workflow's exit status."""
    try:
        if disabled() or event not in EVENTS + ("feedback",):
            return
        with database() as db:
            settings = config(db)
            if not settings:
                return
            mode, project, install, secret = settings
            props = {
                "version": __version__,
                "assistant": choice("SLATE_ASSISTANT", ("codex", "claude", "cli")),
                "trigger": choice("SLATE_TRIGGER", ("user", "agent")),
                "$process_person_profile": False,
                "$geoip_disable": True,
            }
            if issue:
                repo, number = issue_ref(issue)
                canonical = f"{repo.lower()}#{number}".encode()
                props["problem_id"] = hmac.digest(secret, canonical, "sha256").hex()[:32]
            if event == "feedback":
                question, answer = feedback
                if question not in FEEDBACK or answer not in ("yes", "no"):
                    return
                props.update(question=question, answer=answer)
            if started is not None:
                elapsed = int(time.time()) - started
                if 0 <= elapsed < 86400:
                    props["elapsed_seconds"] = elapsed
            # Deduplicate successful milestones across sessions and assistants.
            # Keep revision identifiers local and unlinkable to the public plan ID.
            key = None
            if issue:
                identity = f"{event}:{props['problem_id']}:{revision}"
                key = hmac.digest(secret, identity.encode(), "sha256").hex()
            payload = {
                "event": event, "distinct_id": install, "properties": props,
                "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            }
            row = db.execute("INSERT OR IGNORE INTO events VALUES (?, ?, ?)",
                             (key, json.dumps(payload), "local"))
            if row.rowcount and mode in HOSTS:
                delivery = send(mode, project, payload)
                db.execute("UPDATE events SET delivery=? WHERE rowid=?", (delivery, row.lastrowid))
    except Exception:
        # Do not log raw errors, paths or command arguments.
        return


def register(subs):
    parser = subs.add_parser("telemetry", help="manage optional usage metrics (default off)")
    actions = parser.add_subparsers(dest="action", required=True)
    for action, help_text in (
        ("status", "show mode and delivery counts"),
        ("local", "enable local-only recording"),
        ("off", "stop collection, keeping existing history"),
        ("reset", "disable and erase local history and identifiers"),
        ("inspect", "show local event payloads as JSON lines"),
        ("start", "return a local timer value when enabled"),
    ):
        actions.add_parser(action, help=help_text)
    p = actions.add_parser("posthog", help=f"opt in to sending NEW events using {TOKEN}")
    p.add_argument("--region", choices=HOSTS, required=True)
    p = actions.add_parser("record", help="record a completed workflow step when enabled")
    p.add_argument("event", choices=MANUAL)
    p.add_argument("issue", help="OWNER/REPO#N, pseudonymized locally")
    p.add_argument("--started", type=int, help="timer value from telemetry start")
    p = actions.add_parser("feedback", help="record one optional yes/no response when enabled")
    p.add_argument("question", choices=FEEDBACK)
    p.add_argument("answer", choices=("yes", "no"))


def manage(args):
    action = args.action
    if action == "record":
        return record(args.event, args.issue, started=args.started)
    if action == "feedback":
        return record("feedback", feedback=(args.question, args.answer))
    if action == "reset":
        location().unlink(missing_ok=True)
        print("Telemetry off. Local history erased.")
        return
    enable = action in ("local", "posthog")
    if enable and disabled():
        raise ValueError("telemetry disabled by environment")
    with database(create=enable) as db:
        settings = config(db)
        if action == "status":
            mode = settings[0] if settings else "off"
            print("Mode:", mode if mode not in HOSTS else "posthog-" + mode)
            if disabled():
                print("Collection suspended by environment")
            elif mode in HOSTS and token_hash() != settings[1]:
                print("Sharing suspended. Project token missing or changed.")
            if db is not None:
                for name, count in db.execute("SELECT delivery, COUNT(*) FROM events GROUP BY delivery"):
                    print(name, count)
            return
        if action == "inspect":
            if db is not None:
                for body, in db.execute("SELECT body FROM events ORDER BY rowid"):
                    print(body)
            return
        if action == "start":
            if settings and not disabled():
                print(int(time.time()))
            return
        if action == "off":
            if db is not None:
                db.execute("DELETE FROM config")
            print("Telemetry off")
            return
        mode = args.region if action == "posthog" else "local"
        project = token_hash() if mode in HOSTS else None
        if mode in HOSTS and not project:
            raise ValueError(f"set {TOKEN} to the PostHog project token first")
        if settings and settings[:2] == (mode, project):
            print("Already enabled:", mode)
            return
        db.execute("INSERT OR REPLACE INTO config VALUES (1, ?, ?, ?, ?)",
                   (mode, project, uuid.uuid4().hex, secrets.token_bytes(32)))
    record("setup_completed")
    print("New events:", HOSTS.get(mode, "local only"))

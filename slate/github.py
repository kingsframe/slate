"""Use the operator's gh session for a single explicitly selected repository."""
import json
import re
import subprocess
from datetime import datetime, timezone

from .core import approved, issue_ref, plan_body, snapshot, text, timestamp, verify


def gh(path, data=None, pages=False):
    cmd = ["gh", "api", "--hostname", "github.com", path]
    if pages:
        # Older gh versions lack --slurp. These endpoints always use 100 per page.
        items = []
        seen = set()
        page = 1
        while True:
            batch = gh(f"{path}&page={page}")
            if not isinstance(batch, list) or len(batch) > 100:
                raise ValueError("invalid GitHub page")
            for item in batch:
                if item["id"] in seen:
                    raise ValueError("inconsistent pagination, retry the read")
                seen.add(item["id"])
            items.extend(batch)
            if len(batch) < 100:
                return items
            page += 1
    if data is not None:
        cmd += ["--method", "POST", "--input", "-"]
    raw = subprocess.run(cmd, input=json.dumps(data) if data else None,
                         text=True, capture_output=True, timeout=60)
    if raw.returncode:
        raise RuntimeError(f"gh api {path} failed: {raw.stderr.strip()}")
    return json.loads(raw.stdout)


def issue(repo, number, *, allow_closed=False):
    path = f"repos/{repo}/issues/{number}"
    item = gh(path)
    if ("pull_request" in item or item.get("number") != number
            or ("url" in item and item["url"].lower() != f"https://api.github.com/{path}".lower())):
        raise ValueError("expected a matching issue in the requested repository")
    if item["state"] != "open" and not (allow_closed and item["state"] == "closed"):
        raise ValueError("expected an open issue")
    return item


def comments(repo, item):
    rows = gh(f"repos/{repo}/issues/{item['number']}/comments?per_page=100", pages=True)
    if not isinstance(rows, list) or len(rows) != item.get("comments"):
        raise ValueError("incomplete or changing comment history, retry the read")
    return rows


def check_stops(rows):
    # Free-form objections still require the assistant's review of both threads.
    for row in rows:
        if re.match(r"/slate\s+(stop|revoke|hold|reject|pause)\b", row["body"].strip(), re.I):
            raise ValueError("BLOCKED — review the stop or objection before proceeding")


def report(item):
    return item["title"] + "\n\n" + (item["body"] or "")


def capture(project):
    repo, n = issue_ref(project["issue"])
    return {**project, "report": report(issue(repo, n))}


def same(a, b):
    return a.replace("\r\n", "\n").rstrip() == b.replace("\r\n", "\n").rstrip()


def title_for(n, plan):
    return f"[PLAN] #{n} · Slate {plan['id']}"


def check_report(plan, *, allow_closed=False):
    project = plan["project"]
    repo, n = issue_ref(project["issue"])
    item = issue(repo, n, allow_closed=allow_closed)
    if report(item) != project["report"]:
        raise ValueError("original report changed, first review the new evidence")
    rows = comments(repo, item)
    check_stops(rows)
    return rows


def publish(plan):
    body = plan_body(plan)
    repo, n = issue_ref(plan["project"]["issue"])
    check_report(plan)
    title = title_for(n, plan)
    endpoint = f"repos/{repo}/issues"
    login = gh("user")["login"]
    matches = []
    for item in gh(f"{endpoint}?state=all&creator={login}&per_page=100", pages=True):
        if "pull_request" in item:
            continue
        if item["title"] == title or (item["body"] or "").startswith(body.splitlines()[0]):
            if item["title"] != title or not same(item["body"] or "", body):
                raise ValueError("existing plan edited, inspect it before continuing")
            matches.append(item)
    if len(matches) > 1:
        raise ValueError("multiple plan issues, inspect them before continuing")
    if matches:
        item = matches[0]
        if item["state"] != "open":
            raise ValueError("existing plan issue is closed")
        check_stops(comments(repo, item))
        return item["html_url"]
    created = gh(endpoint, {"title": title, "body": body})
    if created["title"] != title or not same(created["body"], body):
        raise ValueError("GitHub returned a different plan, inspect it before retrying")
    return created["html_url"]


def read_snapshot(body):
    return json.loads(body.replace("\r\n", "\n").rsplit("\n```json\n", 1)[-1].split("\n```")[0])


def published(ref, number, *, reporting=False):
    repo, parent = issue_ref(ref)
    if type(number) is not int or number < 1 or number == parent:
        raise ValueError("expected a separate plan issue")
    item = issue(repo, number, allow_closed=reporting)
    body = item["body"] or ""
    if not body.startswith("<!-- slate-plan:"):
        raise ValueError("expected a Slate plan")
    plan = read_snapshot(body)
    if not same(plan_body(plan), body):
        raise ValueError("modified plan issue")
    if plan["project"]["issue"] != ref:
        raise ValueError("plan does not match the requested project")
    if item["title"] != title_for(parent, plan):
        raise ValueError("modified plan issue title")
    return plan, item


def validate_threads(plan, item, *, reporting=False):
    """Re-read both threads. Only a legacy record can carry an approval."""
    repo, _ = issue_ref(plan["project"]["issue"])
    parent_rows = check_report(plan, allow_closed=reporting)
    rows = comments(repo, item)
    if "format_version" in plan:
        check_stops(rows)
        return None, parent_rows
    url = approved(plan, rows)
    if not url:
        raise ValueError(f"BLOCKED — owner approval required on #{item['number']}")
    return next(c for c in rows if c["html_url"] == url), parent_rows


def check_work(ref, number, expected_owner=None):
    """Validate a published revision. This grants no coding authority."""
    plan, item = published(ref, number)
    owner = plan["project"].get("owner")
    if "format_version" not in plan and not expected_owner:
        raise ValueError("historical approval requires the expected owner")
    if expected_owner is not None and (not owner or owner.lower() != expected_owner.lower()):
        raise ValueError("plan does not match the requested owner")
    comment, _ = validate_threads(plan, item)
    return plan, comment["html_url"] if comment else None


def _release(plan, number, pr, at, evidence):
    verify(plan)
    ref = plan["project"]["issue"]
    repo, _ = issue_ref(ref)
    remote, item = published(ref, number, reporting=True)
    if remote != plan:
        raise ValueError("published plan revision changed")
    comment, rows = validate_threads(plan, item, reporting=True)
    if type(pr) is not int or pr < 1:
        raise ValueError("invalid PR number")
    change = gh(f"repos/{repo}/pulls/{pr}")
    if change["number"] != pr or change["base"]["repo"]["full_name"].lower() != repo.lower():
        raise ValueError("PR does not match the requested repository and number")
    if not change.get("merged_at"):
        raise ValueError("PR is not merged")
    start = comment["updated_at"] if comment else item["created_at"]
    if not (timestamp(start) <= timestamp(change["merged_at"]) <= timestamp(at)
            <= datetime.now(timezone.utc)):
        raise ValueError("expected verified plan, merge, then release, all in the past")
    record = {"pr": pr, "at": at, "evidence": text(evidence, "release evidence"),
              "plan_issue": number}
    if comment:
        record = {"approval": comment["html_url"], **record}
    return record, rows


def release(plan, number, pr, at, evidence):
    return _release(plan, number, pr, at, evidence)[0]


def existing_comment(rows, login, body):
    marker = body.splitlines()[0]
    matches = [r for r in rows if r["user"]["login"].lower() == login.lower()
               and (r["body"] or "").startswith(marker)]
    if len(matches) > 1 or (matches and not same(matches[0]["body"], body)):
        raise ValueError("a conflicting or duplicate record exists, inspect it")
    return matches[0] if matches else None


def verify_release(plan, record):
    current, rows = _release(plan, record["plan_issue"], record["pr"], record["at"], record["evidence"])
    if current != record:
        raise ValueError("release no longer matches GitHub")
    login = gh("user")["login"]
    # A receipt is optional. If present, it also pins the supplied deployment
    # evidence, which the merged PR cannot independently establish.
    receipt = existing_comment(rows, login, receipt_body(plan, record))
    return login, rows, receipt


def post(plan, record, body):
    login, rows, _ = verify_release(plan, record)
    repo, n = issue_ref(plan["project"]["issue"])
    existing = existing_comment(rows, login, body)
    if existing:
        return existing["html_url"]
    result = gh(f"repos/{repo}/issues/{n}/comments", {"body": body})
    if not same(result["body"], body) or result["user"]["login"].lower() != login.lower():
        raise ValueError("unexpected GitHub comment, inspect it before retrying")
    return result["html_url"]


def release_state(plan, record):
    # The unused null "run" keeps release files readable by earlier versions.
    return {"op": "review", "plan": plan, "release": record, "run": None}


def refuse_run(entry):
    """Stop on a release tied to a Centaur run, whose own verdict can no longer be checked."""
    if entry["run"] is not None:
        raise ValueError("this release has a Centaur run ID, which Slate no longer supports. "
                         "Use a v0.7.0 source checkout to review it")


def receipt_body(plan, record):
    # Published receipts are matched exactly, so keep their null "run" field.
    entry = {"plan_issue": record["plan_issue"], "release": record,
             "run": None, "plan_id": plan["id"]}
    return f"<!-- slate-release:{plan['id']} -->\n\n## Deployment receipt\n" + snapshot(entry)


def record_release(state):
    """Write an opt-in recovery point on the parent, under the operator's login."""
    refuse_run(state)
    plan, record = state["plan"], state["release"]
    return post(plan, record, receipt_body(plan, record))


def restore(ref, comment_id):
    repo, n = issue_ref(ref)
    if type(comment_id) is not int or comment_id < 1:
        raise ValueError("invalid receipt ID")
    item = gh(f"repos/{repo}/issues/comments/{comment_id}")
    if (item["user"]["login"].lower() != gh("user")["login"].lower()
            or item["issue_url"].lower() != f"https://api.github.com/repos/{repo}/issues/{n}".lower()
            or item["id"] != comment_id):
        raise ValueError("receipt must be yours and on the given issue")
    receipt = read_snapshot(item["body"])
    refuse_run(receipt)
    plan, _ = published(ref, receipt["plan_issue"], reporting=True)
    record = receipt["release"]
    if (receipt["plan_issue"] != record["plan_issue"]
            or not same(item["body"], receipt_body(plan, record))):
        raise ValueError("receipt and plan disagree")
    _, _, match = verify_release(plan, record)
    if not match or match["id"] != comment_id:
        raise ValueError("missing or conflicting deployment receipt")
    return release_state(plan, record)

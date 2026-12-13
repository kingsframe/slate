"""Use the operator's gh session for a single explicitly selected repository."""
import json
import subprocess
from datetime import datetime, timezone

from .core import approved, issue_ref, plan_body, snapshot, text, timestamp


def gh(path, data=None, pages=False):
    cmd = ["gh", "api", "--hostname", "github.com", path]
    if pages:
        # Older gh versions lack --slurp. These endpoints always use 100 per page.
        items = []
        page = 1
        while True:
            batch = gh(f"{path}&page={page}")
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


def capture(project):
    repo, n = issue_ref(project["issue"])
    item = gh(f"repos/{repo}/issues/{n}")
    if "pull_request" in item or item["state"] != "open":
        raise ValueError("expected an open issue")
    return {**project, "report": item["title"] + "\n\n" + (item["body"] or "")}


def same(a, b):
    return a.replace("\r\n", "\n").rstrip() == b.replace("\r\n", "\n").rstrip()


def publish(plan):
    body = plan_body(plan)
    repo, n = issue_ref(plan["project"]["issue"])
    title = f"[PLAN] #{n} · Slate {plan['id']}"
    endpoint = f"repos/{repo}/issues"
    login = gh("user")["login"]
    for item in gh(f"{endpoint}?state=all&creator={login}&per_page=100", pages=True):
        if "pull_request" not in item and item["title"] == title:
            if not same(item["body"] or "", body):
                raise ValueError("existing plan edited, inspect it before continuing")
            return item["html_url"]
    if capture(plan["project"]) != plan["project"]:
        raise ValueError("report changed, regenerate the plan")
    return gh(endpoint, {"title": title, "body": body})["html_url"]


def approval(plan, number):
    repo, parent = issue_ref(plan["project"]["issue"])
    if number <= 0 or number == parent:
        raise ValueError("specify a separate plan issue")
    endpoint = f"repos/{repo}/issues/{number}"
    item = gh(endpoint)
    if "pull_request" in item or not same(item["body"] or "", plan_body(plan)):
        raise ValueError("wrong or modified plan issue")
    comments = gh(endpoint + "/comments?per_page=100", pages=True)
    url = approved(plan, comments)
    if not url:
        raise ValueError(f"BLOCKED — owner approval required on #{number}")
    return next(c for c in comments if c["html_url"] == url)


def release(plan, number, pr, at, evidence):
    repo, _ = issue_ref(plan["project"]["issue"])
    comment = approval(plan, number)
    if type(pr) is not int or pr < 1:
        raise ValueError("invalid PR number")
    change = gh(f"repos/{repo}/pulls/{pr}")
    if not change.get("merged_at"):
        raise ValueError("PR is not merged")
    if not (timestamp(comment["updated_at"]) <= timestamp(change["merged_at"])
            <= timestamp(at) <= datetime.now(timezone.utc)):
        raise ValueError("expected approval, merge, then release, all in the past")
    return {"approval": comment["html_url"], "pr": pr, "at": at,
            "evidence": text(evidence, "release evidence"), "plan_issue": number}


def post(plan, record, body):
    repo, n = issue_ref(plan["project"]["issue"])
    if approval(plan, record["plan_issue"])["html_url"] != record["approval"]:
        raise ValueError("approval changed")
    endpoint = f"repos/{repo}/issues/{n}/comments"
    login = gh("user")["login"]
    for item in gh(endpoint + "?per_page=100", pages=True):
        content = item["body"] or ""
        if item["user"]["login"] == login and content.startswith(body.splitlines()[0]):
            if not same(content, body):
                raise ValueError("a different result already exists, inspect it")
            return item["html_url"]
    return gh(endpoint, {"body": body})["html_url"]


def record_release(state):
    """Write an opt-in recovery point on the parent, under the operator's login."""
    plan = state["plan"]
    entry = {"plan_issue": state["release"]["plan_issue"], "release": state["release"],
             "run": state["run"], "plan_id": plan["id"]}
    body = f"<!-- slate-release:{plan['id']} -->\n\n## Deployment receipt\n" + snapshot(entry)
    return post(plan, state["release"], body)


def read_snapshot(body):
    return json.loads(body.replace("\r\n", "\n").rsplit("\n```json\n", 1)[-1].split("\n```")[0])


def restore(ref, comment_id):
    repo, n = issue_ref(ref)
    item = gh(f"repos/{repo}/issues/comments/{comment_id}")
    if (item["user"]["login"] != gh("user")["login"] or
            not item["issue_url"].endswith(f"/issues/{n}")):
        raise ValueError("receipt must be yours and on the given issue")
    receipt = read_snapshot(item["body"])
    number = receipt["plan_issue"]
    if type(number) is not int or number < 1:
        raise ValueError("invalid plan number")
    body = gh(f"repos/{repo}/issues/{number}")["body"]
    plan = read_snapshot(body)
    if (plan["id"] != receipt["plan_id"] or plan["project"]["issue"] != ref
            or not same(body, plan_body(plan))):
        raise ValueError("receipt and plan disagree")
    r = receipt["release"]
    if release(plan, number, r["pr"], r["at"], r["evidence"]) != r:
        raise ValueError("release no longer matches GitHub")
    return {"op": "review", "plan": plan, "release": r, "run": receipt["run"]}


def check_work(ref, number, expected_owner):
    """Recover a plan from GitHub and verify its independent trust inputs."""
    repo, parent = issue_ref(ref)
    if number < 1 or number == parent:
        raise ValueError("expected a separate plan issue")
    item = gh(f"repos/{repo}/issues/{number}")
    if "pull_request" in item:
        raise ValueError("expected a plan issue, not a PR")
    if not (item["body"] or "").startswith("<!-- slate-plan:"):
        raise ValueError("expected a Slate plan")
    plan = read_snapshot(item["body"] or "")
    if not isinstance(plan, dict) or not same(plan_body(plan), item["body"]):
        raise ValueError("modified plan issue")
    project = plan["project"]
    if project["issue"] != ref or project["owner"].lower() != expected_owner.lower():
        raise ValueError("plan does not match the requested project and owner")
    if capture(project) != project:
        raise ValueError("original report changed, first review the new evidence")
    comment = approval(plan, number)
    return plan, comment["html_url"]

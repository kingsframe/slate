import copy
import io
import json
import os
from contextlib import redirect_stdout
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from slate.__main__ import EXAMPLES, load, main, parse
from slate.core import approved, evaluate, make_plan, plan_body, verify
from slate import centaur, github


def proposal():
    return make_plan(load(EXAMPLES / "project.json"), load(EXAMPLES / "draft.json"))


def approval_comment(plan):
    return {"user": {"login": "alex"}, "html_url": "https://example.org/approval",
            "updated_at": "2026-09-20T00:00:00Z", "body": "/slate approve " + plan["id"]}


class Rules(unittest.TestCase):
    def setUp(self):
        self.plan = proposal()
        self.release = "2026-10-01T00:00:00Z"
        self.sample = load(EXAMPLES / "sample.json")

    def check(self, **changes):
        return evaluate(self.plan, self.release, {**self.sample, **changes})["verdict"]

    def test_both_directions(self):
        self.assertEqual(self.check(value=80), "Target met")
        self.assertEqual(self.check(value=110), "Target missed")
        self.assertEqual(self.check(value=None), "Inconclusive")
        self.plan = make_plan({**self.plan["project"], "target": 140}, self.plan["draft"])
        self.assertEqual(self.check(value=141, plan_id=self.plan["id"]), "Target met")

    def test_invalid_samples(self):
        for change in ({"plan_id": "other"}, {"metric": "wrong"}, {"source": ""},
                       {"value": True}, {"value": float("nan")}, {"value": "92"},
                       {"observed_at": "2026-10-31T00:59:59+01:00"},
                       {"observed_at": "2026-10-31T00:00:00"}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.check(**change)

    def test_no_approval_by_implication(self):
        good = approval_comment(self.plan)
        self.assertTrue(approved(self.plan, [good]))
        for body in ("Approved", "🤖 " + good["body"], good["body"] + " but please revise"):
            self.assertIsNone(approved(self.plan, [{**good, "body": body}]))
        self.assertIsNone(approved(self.plan, [{**good, "user": {"login": "eve"}}]))
        self.assertIsNone(approved(self.plan, [good, {**good, "body": "/slate revoke"}]))

    def test_edit_invalidates_approval(self):
        self.plan["draft"]["acceptance"] = "trust the agent"
        with self.assertRaises(ValueError):
            verify(self.plan)

    def test_agent_cannot_change_goal(self):
        with self.assertRaises(ValueError):
            make_plan(self.plan["project"], {**self.plan["draft"], "target": 999})

    def test_markdown_is_data(self):
        report = "first\n`````\n## Desired outcome\n```\n@org/team"
        p = make_plan({**self.plan["project"], "report": report}, self.plan["draft"])
        self.assertIn("``````\n" + report + "\n``````", plan_body(p))


class Sandbox(unittest.TestCase):
    """A single simulated repository. Each command reloads its own state."""
    def setUp(self):
        self.plan = proposal()
        self.enterContext(patch.dict(os.environ, SLATE_NO_TELEMETRY="1"))
        self.items = []
        self.comments = []
        self.results = []
        self.merged = "2026-09-25T00:00:00Z"
        self.root = "repos/example/fund-admin/"

    def api(self, path, data=None, pages=False):
        if path == "user":
            return {"login": "slate-test"}
        self.assertTrue(path.startswith(self.root))
        path = path[len(self.root):].split("?")[0]
        if path == "issues/42":
            return {"title": "Late tasks", "body": self.plan["project"]["report"], "state": "open"}
        if path == "issues":
            if pages:
                return self.items
            self.items.append({**data, "html_url": "https://example.org/43"})
            return self.items[-1]
        if path == "issues/43":
            return self.items[0]
        if path == "issues/43/comments":
            return self.comments
        if path == "issues/comments/123":
            return {**self.results[0], "issue_url": "https://api.github.com/repos/example/fund-admin/issues/42"}
        if path == "issues/42/comments":
            if pages:
                return self.results
            self.results.append({**data, "user": {"login": "slate-test"},
                                 "html_url": "https://example.org/result"})
            return self.results[-1]
        if path == "pulls/45":
            return {"merged_at": self.merged}
        self.fail("unexpected route " + path)

    def cli(self, *args):
        with patch.object(sys, "argv", ["slate", *map(str, args)]), \
                patch.object(github, "gh", self.api), redirect_stdout(io.StringIO()) as out:
            main(parse())
            return out.getvalue()

    def test_full_cycle(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            plan, release, sample = [path / name for name in ("plan", "release", "sample")]
            self.cli("plan", EXAMPLES / "project.json", "--github", "--draft",
                     EXAMPLES / "draft.json", "--out", plan)
            self.assertEqual(len(self.items), 0)
            self.cli("publish", plan)
            self.cli("publish", plan)
            self.assertEqual(len(self.items), 1)
            command = ["release", plan, "--plan-issue", 43, "--pr", 45,
                       "--at", "2026-10-01T00:00:00Z", "--evidence", "deploy1", "--out", release]
            with self.assertRaisesRegex(ValueError, "BLOCKED"):
                self.cli(*command)
            self.comments.append(approval_comment(load(plan)))
            self.items[0]["body"] += "edited"
            with self.assertRaisesRegex(ValueError, "modified"):
                self.cli(*command)
            self.items[0]["body"] = plan_body(load(plan))
            self.merged = None
            with self.assertRaisesRegex(ValueError, "not merged"):
                self.cli(*command)
            self.merged = "2026-09-25T00:00:00Z"
            self.cli(*command, "--record")
            stored = release.read_bytes()
            release.unlink()
            self.cli("restore", "example/fund-admin#42", "--comment", 123, "--out", release)
            self.assertEqual(load(release), json.loads(stored))
            sample.write_text(json.dumps({**load(EXAMPLES / "sample.json"), "plan_id": load(plan)["id"]}))
            self.assertIn("Target missed", self.cli("observe", release, sample))
            self.assertEqual(len(self.results), 1)
            self.cli("observe", release, sample, "--post")
            self.cli("observe", release, sample, "--post")
            self.assertEqual(len(self.results), 2)
            self.comments.append({**self.comments[0], "body": "/slate revoke"})
            with self.assertRaisesRegex(ValueError, "BLOCKED"):
                self.cli("observe", release, sample, "--post")

    def test_parent_approval_not_accepted(self):
        with self.assertRaisesRegex(ValueError, "separate"):
            github.approval(self.plan, 42)


class Client(unittest.TestCase):
    def test_idempotent_submission(self):
        args = {"op": "plan", "project": proposal()["project"]}
        with patch.object(centaur, "api", return_value={"run_id": "run1"}) as request:
            centaur.start(args)
            centaur.start(copy.deepcopy(args))
            self.assertEqual(request.call_args_list[0], request.call_args_list[1])

    def test_completed_review_not_resent(self):
        with patch.object(centaur, "api", return_value={
                "run": {"status": "completed", "result": {"output": {"value": 1}}}}) as request:
            self.assertEqual(centaur.observe("run1", {}), {"value": 1})
            self.assertTrue(all(len(call.args) == 1 for call in request.call_args_list))

    def test_credentials_stay_on_https_or_loopback(self):
        with patch.dict(os.environ, {"CENTAUR_API_URL": "http://example.org"}):
            with self.assertRaises(ValueError):
                centaur.api("runs")

import copy
import io
import json
import os
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from slate.__main__ import EXAMPLES, load, main, parse, save
from slate.core import approved, evaluate, make_plan, plan_body, verify
from slate import github


LEGACY = Path(__file__).parent / "fixtures/v0.3.1"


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
        self.assertIsNone(approved(self.plan, [approval_comment(self.plan)]))
        self.plan = load(LEGACY / "plan.json")
        good = load(LEGACY / "approval.json")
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
        self.parent = {"title": "Late tasks", "body": self.plan["project"]["report"],
                       "state": "open", "number": 42}
        self.items = []
        self.comments = []
        self.results = []
        self.merged = "2026-09-25T00:00:00Z"
        self.root = "repos/example/fund-admin/"
        self.pr_repo = "example/fund-admin"

    def api(self, path, data=None, pages=False):
        if path == "user":
            return {"login": "slate-test"}
        self.assertTrue(path.startswith(self.root))
        path = path[len(self.root):].split("?")[0]
        if path == "issues/42":
            return {**self.parent, "comments": len(self.results)}
        if path == "issues":
            if pages:
                return [{**item, "comments": len(self.comments)} for item in self.items]
            self.items.append({**data, "html_url": "https://example.org/43", "number": 43,
                               "state": "open", "comments": 0, "created_at": "2026-09-10T00:00:00Z"})
            return self.items[-1]
        if path == "issues/43":
            return {**self.items[0], "comments": len(self.comments)}
        if path == "issues/43/comments":
            return self.comments
        if path == "issues/comments/123":
            return {**self.results[0], "issue_url": "https://api.github.com/repos/example/fund-admin/issues/42"}
        if path == "issues/42/comments":
            if pages:
                return self.results
            self.results.append({**data, "id": 123 + len(self.results), "user": {"login": "slate-test"},
                                 "html_url": "https://example.org/result"})
            return self.results[-1]
        if path == "pulls/45":
            return {"merged_at": self.merged, "number": 45,
                    "base": {"repo": {"full_name": self.pr_repo}}}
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
            checked = self.cli("check", self.plan["project"]["issue"], "--plan-issue", 43)
            self.assertEqual(json.loads(checked), {k: load(plan)[k] for k in ("id", "draft")})
            with self.assertRaisesRegex(ValueError, "revision"):
                self.cli("check", self.plan["project"]["issue"], "--plan-issue", 43, "--plan-id", "wrong")
            self.items[0]["body"] += "edited"
            with self.assertRaisesRegex(ValueError, "modified"):
                self.cli(*command)
            self.items[0]["body"] = plan_body(load(plan))
            self.merged = None
            with self.assertRaisesRegex(ValueError, "not merged"):
                self.cli(*command)
            self.merged = "2026-09-25T00:00:00Z"
            self.cli(*command, "--record")
            self.cli(*command, "--record")
            self.assertEqual(len(self.results), 1)
            self.assertNotIn("approval", self.results[0]["body"])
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
            changed = {**load(sample), "value": None}
            sample.write_text(json.dumps(changed))
            self.assertIn("Inconclusive", self.cli("observe", release, sample))
            with self.assertRaisesRegex(ValueError, "conflicting"):
                self.cli("observe", release, sample, "--post")
            self.assertEqual(len(self.results), 2)
            sample.write_text(json.dumps({**changed, "observed_at": "2999-01-01T00:00:00Z"}))
            with self.assertRaisesRegex(ValueError, "future"):
                self.cli("observe", release, sample)
            sample.write_text(json.dumps(changed))
            self.comments.append({"body": "/slate revoke"})
            with self.assertRaisesRegex(ValueError, "BLOCKED"):
                self.cli("observe", release, sample, "--post")

    def test_parent_cannot_be_plan(self):
        with self.assertRaisesRegex(ValueError, "separate"):
            github.check_work(self.plan["project"]["issue"], 42)

    def test_unmeasured_release_and_partial_inputs(self):
        with tempfile.TemporaryDirectory() as folder:
            project, plan, release = (Path(folder) / name for name in ("input", "plan", "release"))
            data = {"issue": "example/fund-admin#42", "report": "Late tasks\n\n" + self.parent["body"]}
            project.write_text(json.dumps({**data, "metric": "time", "baseline": 3}))
            with redirect_stderr(io.StringIO()) as warning:
                self.cli("plan", project, "--draft", EXAMPLES / "draft.json", "--out", plan)
            self.assertEqual(warning.getvalue().strip().split(": ")[1], "baseline_source, target, window_hours")
            self.assertEqual(load(plan)["project"], data)
            self.assertEqual(self.items, [])
            self.cli("publish", plan)
            self.assertNotIn("approval", self.cli("check", data["issue"], "--plan-issue", 43))
            output = self.cli("release", plan, "--plan-issue", 43, "--pr", 45, "--at",
                              "2026-10-01T00:00:00Z", "--evidence", "build",
                              "--record", "--out", release)
            self.assertNotIn("Review due", output)
            with self.assertRaisesRegex(ValueError, "missing measurement fields"):
                self.cli("observe", release, EXAMPLES / "sample.json", "--post")
            self.assertEqual(len(self.results), 1)

    def publish_current(self):
        self.enterContext(patch.object(github, "gh", self.api))
        plan = make_plan(github.capture(self.plan["project"]), self.plan["draft"])
        github.publish(plan)
        return plan

    def test_identity_report_and_later_stops(self):
        plan = self.publish_current()
        ref = plan["project"]["issue"]
        for item in (self.parent, self.items[0]):
            for change in ({"state": "closed"}, {"pull_request": {}}, {"number": 99},
                           {"title": "updated"}, {"url": "https://api.github.com/repos/wrong/project/issues/42"}):
                with self.subTest(change=change), patch.dict(item, change), self.assertRaises(ValueError):
                    github.check_work(ref, 43)
        with self.assertRaisesRegex(ValueError, "project"):
            github.check_work("example/fund-admin#44", 43)
        self.parent["body"] += "changed"
        with self.assertRaisesRegex(ValueError, "changed"):
            github.publish(plan)
        self.parent["body"] = self.plan["project"]["report"]
        for thread in (self.results, self.comments):
            thread.append({"body": "/slate stop\nEvidence disputed."})
            with self.assertRaisesRegex(ValueError, "BLOCKED"):
                github.check_work(ref, 43)
            with self.assertRaisesRegex(ValueError, "BLOCKED"):
                github.publish(plan)
            thread.clear()
        self.assertEqual(len(self.items), 1)

    def test_wrong_pr_repository_and_changed_revision(self):
        plan = self.publish_current()
        args = (43, 45, "2026-10-01T00:00:00Z", "deploy1")
        with patch.object(self, "pr_repo", "other/fund-admin"), self.assertRaisesRegex(ValueError, "PR"):
            github.release(plan, *args)
        new = make_plan(plan["project"], {**plan["draft"], "acceptance": "Different goal"})
        self.items[0].update(title="[PLAN] #42 · Slate " + new["id"], body=plan_body(new))
        with self.assertRaisesRegex(ValueError, "revision"):
            github.release(plan, *args)
        self.assertEqual(self.results, [])

    def test_demo_without_approval(self):
        output = self.cli("demo")
        self.assertIn("Target missed", output)
        self.assertIn(load(EXAMPLES / "sample.json")["plan_id"], output)
        self.assertNotIn("approv", output.lower())
        self.assertEqual(self.items, [])
        self.assertEqual(self.results, [])

    def test_recheck_release_and_conflicts(self):
        plan = self.publish_current()
        ref = plan["project"]["issue"]
        at = "2026-10-01T00:00:00Z"
        for merged in ("2026-09-01T00:00:00Z", "2026-10-02T00:00:00Z", None):
            with patch.object(self, "merged", merged), self.assertRaises(ValueError):
                github.release(plan, 43, 45, at, "release")
        for pr, when, evidence in ((0, at, "demo"), (45, at, " "), (45, "2999-01-01T00:00:00Z", "demo")):
            with self.assertRaises(ValueError):
                github.release(plan, 43, pr, when, evidence)
        record = github.release(plan, 43, 45, at, "deploy1")
        state = {"op": "review", "plan": plan, "run": None, "release": record}
        github.record_release(state)
        self.assertEqual(github.restore(ref, 123), state)
        with self.assertRaisesRegex(ValueError, "conflicting"):
            github.record_release({**state, "release": {**record, "evidence": "deploy2"}})
        with self.assertRaisesRegex(ValueError, "conflicting"):
            github.post(plan, {**record, "evidence": "different"}, "result")
        with patch.dict(self.results[0]["user"], login="other"), self.assertRaisesRegex(ValueError, "yours"):
            github.restore(ref, 123)
        with patch.dict(self.results[0], body=self.results[0]["body"] + "edit"), self.assertRaises(ValueError):
            github.restore(ref, 123)
        self.results.append({**self.results[0], "id": 124})
        with self.assertRaisesRegex(ValueError, "conflicting"):
            github.restore(ref, 123)
        self.results.pop()
        with patch.object(self, "merged", None), self.assertRaisesRegex(ValueError, "not merged"):
            github.post(plan, record, "result")
        with self.assertRaisesRegex(ValueError, "no longer matches"):
            github.post(plan, {**record, "approval": "invented"}, "result")
        with patch.dict(self.parent, body="revised"), self.assertRaisesRegex(ValueError, "changed"):
            github.restore(ref, 123)
        with patch.dict(self.parent, state="closed"):
            self.assertEqual(github.restore(ref, 123), state)
        self.assertEqual(len(self.results), 1)

    def test_centaur_releases_are_refused(self):
        plan = self.publish_current()
        record = github.release(plan, 43, 45, "2026-10-01T00:00:00Z", "deploy1")
        state = github.release_state(plan, record)
        legacy = {**state, "run": "run1"}
        body = github.receipt_body(plan, record)
        legacy_body = body.replace('"run": null', '"run": "run1"')
        self.assertNotEqual(body, legacy_body)
        receipt = {"id": 123, "user": {"login": "slate-test"}, "html_url": "https://example.org/result"}
        with tempfile.TemporaryDirectory() as folder:
            release, sample = (Path(folder) / name for name in ("release", "sample"))
            sample.write_text(json.dumps({**load(EXAMPLES / "sample.json"), "plan_id": plan["id"]}))
            for name, thread in (("no receipt", []), ("conflicting receipt", [{**receipt, "body": body}]),
                                 ("matching receipt", [{**receipt, "body": legacy_body}])):
                self.results = copy.deepcopy(thread)
                release.write_text(json.dumps(legacy))
                for flags in ((), ("--post",)):
                    with self.subTest(name, flags=flags), self.assertRaisesRegex(ValueError, "Centaur"):
                        self.cli("observe", release, sample, *flags)
                with self.subTest(name, action="record"), self.assertRaisesRegex(ValueError, "Centaur"):
                    github.record_release(legacy)
                with self.subTest(name, action="unchanged"):
                    self.assertEqual(self.results, thread)
            # Clearing the local ID cannot get past a published Centaur receipt.
            self.results = [{**receipt, "body": legacy_body}]
            release.write_text(json.dumps(state))
            with self.assertRaisesRegex(ValueError, "conflicting"):
                self.cli("observe", release, sample, "--post")
            with self.assertRaisesRegex(ValueError, "Centaur"):
                github.restore(plan["project"]["issue"], 123)
            self.assertEqual(len(self.results), 1)

    def test_historical_receipt_and_revocation(self):
        self.enterContext(patch.object(github, "gh", self.api))
        state = load(LEGACY / "release.json")
        self.parent.update(title="Issue title", body="Description")
        plan = state["plan"]
        ref = plan["project"]["issue"]
        self.assertEqual(plan_body(plan), (LEGACY / "plan.md").read_text())
        github.publish(plan)
        with self.assertRaisesRegex(ValueError, "owner"):
            github.check_work(ref, 43)
        with self.assertRaisesRegex(ValueError, "BLOCKED"):
            github.check_work(ref, 43, "alex")
        self.comments.append(load(LEGACY / "approval.json"))
        self.assertEqual(github.check_work(ref, 43, "alex"), (plan, state["release"]["approval"]))
        github.record_release(state)
        self.assertEqual(self.results[0]["body"], (LEGACY / "receipt.md").read_text())
        self.assertEqual(github.restore(ref, 123), state)
        self.comments.append(load(LEGACY / "revocation.json"))
        with self.assertRaisesRegex(ValueError, "BLOCKED"):
            github.restore(ref, 123)
        with self.assertRaisesRegex(ValueError, "BLOCKED"):
            github.post(plan, state["release"], "result")


class Formats(unittest.TestCase):
    def test_minimal_and_contact(self):
        p = {"issue": "example/fund-admin#42", "report": "Issue title\n\nDescription"}
        draft = proposal()["draft"]
        plan = make_plan(p, draft)
        verify(plan)
        self.assertEqual(plan["format_version"], 1)
        self.assertEqual(plan["project"], p)
        self.assertNotIn("approve", plan_body(plan))
        self.assertNotIn("Desired outcome", plan_body(plan))
        with_contact = make_plan({**p, "owner": "alex"}, draft)
        self.assertIn("Contact: alex", plan_body(with_contact))
        self.assertIsNone(approved(with_contact, [approval_comment(with_contact)]))
        for invalid in ({"owner": "@alex"}, {"owner": None}, {"unknown": 1}, {"metric": "rate"}):
            with self.assertRaises(ValueError):
                make_plan({**p, **invalid}, draft)
        for version in (True, None, 1.0, 2):
            with self.assertRaisesRegex(ValueError, "unsupported"):
                verify({**plan, "format_version": version})

    def test_format_identity_and_no_overwrite(self):
        legacy = load(LEGACY / "project.json")
        draft = load(LEGACY / "draft.json")
        old = {"id": "f2d48952c8260c51", "project": legacy, "draft": draft}
        verify(old)
        self.assertEqual(plan_body(old), (LEGACY / "example.md").read_text())
        self.assertEqual(evaluate(old, "2026-10-01T00:00:00Z", load(LEGACY / "sample.json"))["verdict"],
                         "Target missed")
        current = make_plan(legacy, draft)
        self.assertNotEqual(current["id"], old["id"])
        with self.assertRaises(ValueError):
            verify({**old, "format_version": 1})
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "plan.json"
            save(path, old)
            before = path.read_bytes()
            with self.assertRaises(FileExistsError):
                save(path, current)
            self.assertEqual(before, path.read_bytes())

    def test_incomplete_pagination(self):
        first = [{"id": i} for i in range(100)]
        page = lambda rows: subprocess.CompletedProcess([], 0, json.dumps(rows))
        for last in (page([first[0]]), subprocess.CompletedProcess([], 1, "", "failed")):
            with patch("subprocess.run", side_effect=[page(first), last]), self.assertRaises((RuntimeError, ValueError)):
                github.gh("issues?per_page=100", pages=True)
        with patch("subprocess.run", side_effect=[page(first), page([{"id": 100}])]):
            self.assertEqual(len(github.gh("issues?per_page=100", pages=True)), 101)
        with patch.object(github, "gh", return_value=[]), self.assertRaisesRegex(ValueError, "incomplete"):
            github.comments("org/repo", {"number": 11, "comments": 1})

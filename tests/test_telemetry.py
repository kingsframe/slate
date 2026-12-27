"""Exercise both consent modes and the real CLI with no outbound requests."""
from contextlib import redirect_stdout
from io import StringIO
import json
import os
from pathlib import Path
import stat
import sys
import tempfile
import unittest
from unittest.mock import patch

from slate import github, telemetry
from slate.__main__ import EXAMPLES, load, main, parse
from tests.test_cycle import LEGACY, proposal


class Telemetry(unittest.TestCase):
    def setUp(self):
        home = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.dict(os.environ, {
            "HOME": home, "USERPROFILE": home, "SLATE_ASSISTANT": "codex",
            "SLATE_TRIGGER": "user", telemetry.TOKEN: "phc_testonly123",
        }, clear=True))
        self.home = Path(home)
        self.http = self.enterContext(patch("slate.telemetry.http.client.HTTPSConnection"))
        self.conn = self.http.return_value
        self.conn.getresponse.return_value.status = 200

    def cli(self, *args):
        with patch.object(sys, "argv", ["slate", *map(str, args)]), redirect_stdout(StringIO()) as out:
            main(parse())
            return out.getvalue().strip()

    def metrics(self, *args):
        return self.cli("telemetry", *args)

    def events(self):
        return [json.loads(line) for line in self.metrics("inspect").splitlines()]

    def test_default_off_even_with_project_token(self):
        self.assertEqual(self.metrics("status"), "Mode: off")
        self.assertEqual(self.metrics("start"), "")
        self.metrics("record", "problem_captured", "a/b#1")
        self.metrics("feedback", "useful", "yes")
        self.assertEqual(self.events(), [])
        self.assertFalse(telemetry.location().parent.exists())
        self.http.assert_not_called()

    def test_local_minimization_timing_and_cross_assistant_deduplication(self):
        self.metrics("local")
        self.metrics("local")
        with patch("time.time", return_value=1000):
            start = self.metrics("start")
        with patch("time.time", return_value=1038):
            self.metrics("record", "problem_captured", "Acme/MyPrivateApp#100", "--started", start)
        os.environ["SLATE_ASSISTANT"] = "claude"
        self.metrics("record", "problem_captured", "acme/myprivateapp#100")
        self.metrics("record", "triage_completed", "acme/myprivateapp#100")
        self.metrics("record", "problem_captured", "acme/myprivateapp#101")
        events = self.events()
        self.assertEqual([e["event"] for e in events],
                         ["setup_completed", "problem_captured", "triage_completed", "problem_captured"])
        self.assertEqual(len({e["distinct_id"] for e in events}), 1)
        a, b, c = [e["properties"] for e in events[1:]]
        self.assertEqual((a["assistant"], b["assistant"]), ("codex", "claude"))
        self.assertEqual(a["elapsed_seconds"], 38)
        self.assertEqual(a["problem_id"], b["problem_id"])
        self.assertNotEqual(b["problem_id"], c["problem_id"])
        self.assertNotIn("myprivateapp", json.dumps(events).lower())
        if os.name == "posix":
            self.assertEqual(stat.S_IMODE(telemetry.location().stat().st_mode), 0o600)
        self.http.assert_not_called()

    def test_remote_is_explicit_pinned_and_only_sends_new_events(self):
        self.metrics("local")
        self.metrics("record", "problem_captured", "private/product#3")
        self.metrics("posthog", "--region", "eu")
        self.http.assert_called_once_with("eu.i.posthog.com", timeout=1)
        self.assertEqual(self.conn.request.call_count, 1)
        self.assertNotEqual(self.events()[0]["distinct_id"], self.events()[-1]["distinct_id"])
        self.metrics("record", "triage_completed", "private/product#3")
        method, path, body, headers = self.conn.request.call_args.args
        self.assertEqual((method, path), ("POST", "/i/v0/e/"))
        sent = json.loads(body)
        self.assertEqual(sent.pop("api_key"), "phc_testonly123")
        self.assertEqual(sent, self.events()[-1])
        self.assertNotIn("private", body)
        self.assertFalse(sent["properties"]["$process_person_profile"])
        self.assertTrue(sent["properties"]["$geoip_disable"])
        self.assertNotIn(b"phc_testonly", telemetry.location().read_bytes())
        os.environ[telemetry.TOKEN] = "phc_anothertoken"
        self.metrics("record", "problem_captured", "private/product#4")
        self.assertIn("skipped 1", self.metrics("status"))
        self.assertEqual(self.conn.request.call_count, 2)

    def test_off_reset_do_not_track_and_ci(self):
        self.metrics("posthog", "--region", "us")
        for key in ("CI", "SLATE_NO_TELEMETRY", "DO_NOT_TRACK"):
            with patch.dict(os.environ, {key: "1"}):
                self.metrics("record", "problem_captured", "acme/project#5")
                self.assertEqual(self.metrics("start"), "")
                with self.assertRaises(ValueError):
                    self.metrics("local")
        self.metrics("off")
        self.metrics("record", "decision_recorded", "acme/project#5")
        self.assertEqual(len(self.events()), 1)
        self.assertEqual(self.conn.request.call_count, 1)
        self.metrics("reset")
        self.assertFalse(telemetry.location().exists())

    def test_failure_does_not_disrupt_commands_or_leak_content(self):
        self.metrics("local")
        with patch.object(github, "check_work", side_effect=ValueError("secret text")):
            with self.assertRaisesRegex(ValueError, "secret text"):
                self.cli("check", "private/app#4", "--plan-issue", 6, "--owner", "kai")
        self.assertEqual(self.events()[-1]["event"], "workflow_failed")
        self.assertNotIn("secret text", self.metrics("inspect"))
        self.conn.request.side_effect = TimeoutError("ignored")
        self.metrics("posthog", "--region", "us")
        plan = load(LEGACY / "plan.json")
        with patch.object(github, "check_work", return_value=(plan, "example")):
            self.assertIn("approval", self.cli("check", "a/b#42", "--plan-issue", 43, "--owner", "alex"))
        self.assertEqual(self.events()[-1]["event"], "plan_approved")
        self.assertIn("failed 2", self.metrics("status"))
        with patch("slate.telemetry.location", side_effect=OSError("read only")):
            telemetry.record("plan_created", "a/b#42")

    def test_current_validation_never_records_approval(self):
        self.metrics("local")
        with patch.object(github, "check_work", return_value=(proposal(), None)):
            result = self.cli("check", "example/fund-admin#42", "--plan-issue", 43)
        self.assertNotIn("approval", result)
        self.assertEqual([e["event"] for e in self.events()], ["setup_completed"])

    def test_demo_and_previews_excluded_and_plan_retries_deduplicated(self):
        self.metrics("local")
        self.cli("demo")
        plan = self.home / "plan.json"
        args = ["plan", EXAMPLES / "project.json", "--draft", EXAMPLES / "draft.json", "--out", plan]
        self.cli(*args)
        self.assertEqual(len(self.events()), 1)
        with patch.object(github, "capture", return_value=load(plan)["project"]):
            self.cli(*args, "--github")
        with patch.object(github, "publish", return_value="issue"):
            self.cli("publish", plan)
        self.assertEqual([e["event"] for e in self.events()], ["setup_completed", "plan_created"])
        for value in ("fund-admin", "alex", load(plan)["id"]):
            self.assertNotIn(value, self.metrics("inspect"))

    def test_allowlist_and_optional_feedback(self):
        for invalid in ("", "phx_personal", "https://example.org"):
            with patch.dict(os.environ, {telemetry.TOKEN: invalid}), self.assertRaises(ValueError):
                self.metrics("posthog", "--region", "us")
        self.metrics("local")
        os.environ.update(SLATE_ASSISTANT="secret", SLATE_TRIGGER="private-project")
        telemetry.record("secret")
        telemetry.record("feedback", feedback=("useful", "secret"))
        self.metrics("feedback", "useful", "yes")
        props = self.events()[-1]["properties"]
        self.assertEqual((props["question"], props["answer"]), ("useful", "yes"))
        self.assertEqual((props["assistant"], props["trigger"]), ("unknown", "unknown"))
        self.assertEqual(len(self.events()), 2)
        self.http.assert_not_called()

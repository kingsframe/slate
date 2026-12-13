"""No live issues or model credentials required."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from scripts.install import install, SOURCE
from slate import github
from slate.__main__ import main, parse
from slate.core import make_plan, plan_body
from tests.test_cycle import approval_comment, proposal

SKILLS = {"slate-" + name for name in ("new", "triage", "plan", "work", "loop", "review", "list")}


class NativeInstall(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "consumer project"
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)

    def apply(self, *args, **kwargs):
        with redirect_stdout(StringIO()):
            return install(self.root, *args, **kwargs)

    def test_shared_sources(self):
        for name in SKILLS:
            src = SOURCE / ".agents/skills" / name / "SKILL.md"
            self.assertEqual(src.read_bytes(), (SOURCE / ".claude/skills" / name / "SKILL.md").read_bytes())
            self.assertIn("name: " + name + "\n", src.read_text())
            self.assertIn("description: >-", src.read_text())
            self.assertLess(len(src.read_text().splitlines()), 150)

    def test_copy_into_other_repo(self):
        count = self.apply(dry_run=True)
        self.assertFalse((self.root / ".agents").exists())
        self.assertEqual(self.apply(), count)
        self.assertEqual(self.apply(), 0)
        for harness in (".agents", ".claude"):
            base = self.root / harness / "skills"
            self.assertEqual({p.name for p in base.iterdir()}, SKILLS)
            content = (base / "slate-plan/SKILL.md").read_text()
            self.assertIn("python3 .slate-tools plan", content)
            self.assertNotIn("python3 -m slate", content)
        result = subprocess.check_output([sys.executable, ".slate-tools", "demo"],
                                         cwd=self.root, text=True)
        self.assertIn("Target missed", result)
        for filename in ("centaur.py", "ollama.py"):
            self.assertFalse((self.root / ".slate-tools/slate" / filename).exists())
        call = [sys.executable, ".slate-tools", "plan", ".slate-tools/examples/project.json",
                "--draft", ".slate-tools/examples/draft.json"]
        output = subprocess.check_output(call, cwd=self.root, text=True)
        self.assertIn("## Desired outcome", output)
        self.assertTrue((self.root / ".slate/plan.json").is_file())
        subprocess.run(["git", "check-ignore", "-q", ".slate/42-v1/plan.json"],
                       cwd=self.root, check=True)

    def test_single_harness(self):
        self.apply("claude")
        self.assertFalse((self.root / ".agents").exists())
        self.assertTrue((self.root / ".claude/skills/slate-work/SKILL.md").exists())

    def test_conflict_caught_before_any_write(self):
        p = self.root / ".claude/skills/slate-work/SKILL.md"
        p.parent.mkdir(parents=True)
        p.write_text("existing local skill")
        with self.assertRaisesRegex(ValueError, "conflict"):
            self.apply()
        self.assertFalse((self.root / ".agents").exists())
        self.assertEqual(p.read_text(), "existing local skill")

    def test_directory_redirect_refused(self):
        (self.root / ".claude").symlink_to(self.root.parent, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "unsafe"):
            self.apply()
        self.assertFalse((self.root / ".agents").exists())


class WorkGate(unittest.TestCase):
    def setUp(self):
        draft = proposal()
        self.plan = make_plan({**draft["project"], "report": "Issue title\n\nDescription"}, draft["draft"])
        self.routes = {
            "issues/42": {"title": "Issue title", "body": "Description", "state": "open"},
            "issues/43": {"body": plan_body(self.plan)},
            "issues/43/comments": [approval_comment(self.plan)],
        }
        mock = patch.object(github, "gh", self.read)
        mock.start()
        self.addCleanup(mock.stop)

    def read(self, route, data=None, pages=False):
        self.assertIsNone(data, "work check must be read only")
        return self.routes[route.split("?")[0].removeprefix("repos/example/fund-admin/")]

    def check(self, **overrides):
        return github.check_work(**{"ref": self.plan["project"]["issue"], "number": 43,
                                    "expected_owner": "alex", **overrides})

    def test_fresh_session_can_validate_and_recover(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "approved.json"
            argv = ["slate", "check", self.plan["project"]["issue"], "--plan-issue", "43",
                    "--owner", "alex", "--out", str(path)]
            self.enterContext(patch("slate.telemetry.disabled", return_value=True))
            with patch.object(sys, "argv", argv), redirect_stdout(StringIO()) as output:
                main(parse())
            self.assertEqual(json.loads(path.read_text()), self.plan)
            self.assertEqual(json.loads(output.getvalue())["approval"], "https://example.org/approval")

    def test_untrusted_owner_or_parent(self):
        with self.assertRaisesRegex(ValueError, "owner"):
            self.check(expected_owner="mallory")
        with self.assertRaisesRegex(ValueError, "project"):
            self.check(ref="example/fund-admin#41")

    def test_stale_parent(self):
        self.routes["issues/42"]["body"] = "different problem"
        with self.assertRaisesRegex(ValueError, "changed"):
            self.check()

    def test_edited_plan(self):
        self.routes["issues/43"]["body"] += "new requirements"
        with self.assertRaisesRegex(ValueError, "modified"):
            self.check()

    def test_revoked(self):
        self.routes["issues/43/comments"].append({**approval_comment(self.plan), "body": "/slate revoke"})
        with self.assertRaisesRegex(ValueError, "BLOCKED"):
            self.check()

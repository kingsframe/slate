"""No live issues or model credentials required."""
from contextlib import redirect_stdout
from io import StringIO
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from scripts.check_skills import EXPECTED
from scripts.install import install, SOURCE
from slate import github
from slate.__main__ import main, parse
from tests.test_cycle import LEGACY, approval_comment

SKILLS = {".agents": EXPECTED["codex"], ".claude": EXPECTED["claude"]}


class NativeInstall(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "consumer project"
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)

    def apply(self, *args, **kwargs):
        with redirect_stdout(StringIO()):
            return install(self.root, *args, **kwargs)

    def test_skill_sources(self):
        for harness, expected in SKILLS.items():
            self.assertEqual({p.name for p in (SOURCE / harness / "skills").glob("slate-*")}, expected)
        for name in EXPECTED["codex"]:
            skill = SOURCE / ".agents/skills" / name
            text = (skill / "SKILL.md").read_text()
            self.assertIn("name: " + name + "\n", text)
            self.assertIn("description: >-", text)
            self.assertLess(len(text.splitlines()), 150)
            self.assertIn("$" + name, (skill / "agents/openai.yaml").read_text())
        for name in EXPECTED["claude"]:
            src = SOURCE / ".agents/skills" / name / "SKILL.md"
            self.assertEqual(src.read_bytes(), (SOURCE / ".claude/skills" / name / "SKILL.md").read_bytes())

    def test_copy_into_other_repo(self):
        count = self.apply(dry_run=True)
        self.assertFalse((self.root / ".agents").exists())
        self.assertEqual(self.apply(), count)
        self.assertEqual(self.apply(), 0)
        for harness, expected in SKILLS.items():
            base = self.root / harness / "skills"
            self.assertEqual({p.name for p in base.iterdir()}, expected)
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

    def test_claude_only(self):
        self.apply("claude")
        self.assertFalse((self.root / ".agents").exists())
        self.assertEqual({p.name for p in (self.root / ".claude/skills").iterdir()}, EXPECTED["claude"])

    def test_codex_only(self):
        self.apply("codex")
        self.assertFalse((self.root / ".claude").exists())
        feature = Path(".agents/skills/slate-feature")
        ui = feature / "agents/openai.yaml"
        self.assertEqual((self.root / ui).read_bytes(), (SOURCE / ui).read_bytes())
        content = (self.root / feature / "SKILL.md").read_text()
        self.assertIn("python3 .slate-tools note read", content)
        self.assertIn("python3 .slate-tools note save", content)
        self.assertNotIn("python3 -m slate", content)
        env = {"PATH": os.environ["PATH"], "HOME": str(self.root.parent)}
        note = subprocess.check_output([sys.executable, ".slate-tools", "note", "read"],
                                       cwd=self.root, env=env, text=True)
        self.assertIn("version: missing", note)
        self.assertIn("ignored: yes", note)
        self.assertFalse((self.root / ".slate/feature.md").exists())

    def test_standalone_workflows_and_note_survive_repeat_install(self):
        self.apply()
        for harness, expected in SKILLS.items():
            for name in expected:
                with self.subTest(harness=harness, skill=name):
                    src = SOURCE / ".agents/skills" / name
                    dst = self.root / harness / "skills" / name
                    workflow = (src / "SKILL.md").read_text()
                    self.assertEqual((dst / "SKILL.md").read_text(),
                                     workflow.replace("python3 -m slate", "python3 .slate-tools"))
                    if harness == ".agents":
                        ui = "agents/openai.yaml"
                        self.assertEqual((dst / ui).read_bytes(), (src / ui).read_bytes())
        # A copied project has no router or source installation to rely on.
        self.assertFalse((self.root / "skills/slate").exists())
        env = {"PATH": os.environ["PATH"], "HOME": str(self.root.parent)}
        cli = [sys.executable, "-IB", ".slate-tools", "note"]
        text = "# Tours\n## v1 · In progress\n- **Next** Verify a fresh read.\n"
        saved = subprocess.check_output([*cli, "save", "--expect", "missing"],
                                        input=text, cwd=self.root, env=env, text=True)
        self.assertEqual(self.apply(), 0)
        current = subprocess.check_output([*cli, "read"], cwd=self.root, env=env, text=True)
        self.assertEqual(current, saved + "ignored: yes\n\n" + text)

    def test_project_note_revision_is_readable_by_plugin(self):
        self.apply("codex")
        env = {"PATH": os.environ["PATH"], "HOME": str(self.root.parent)}

        def note(source, *args, body=None):
            return subprocess.check_output([sys.executable, "-IB", source, "note", *args],
                                           cwd=self.root, env=env, input=body, text=True,
                                           stderr=subprocess.PIPE)

        old = "# Tours\n## v1\n- **C1** Show the published title.\n"
        saved = note(SOURCE, "save", "--expect", "missing", body=old)
        version = saved.removeprefix("version: ").strip()
        revised = old + (
            "\n## v2 · in progress\n- **Assignment** Verify reopening and stop.\n"
            "- **Decision** Only published titles reach the guide.\n"
            "- **Evidence** C1 passed on first open.\n- **Next** Reopen as guide.\n"
            "- **Suggestion** Evaluate search later.\n"
        )
        latest = note(".slate-tools", "save", "--expect", version, body=revised)
        with self.assertRaises(subprocess.CalledProcessError):
            note(SOURCE, "save", "--expect", version, body=old)
        self.assertEqual(note(SOURCE, "read"), latest + "ignored: yes\n\n" + revised)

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
        self.plan = json.loads((LEGACY / "plan.json").read_text())
        self.routes = {
            "issues/42": {"title": "Issue title", "body": "Description", "state": "open",
                          "number": 42, "comments": 0},
            "issues/42/comments": [],
            "issues/43": {"body": (LEGACY / "plan.md").read_text(), "number": 43,
                          "title": "[PLAN] #42 · Slate " + self.plan["id"], "state": "open", "comments": 1},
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
        self.routes["issues/43"]["comments"] += 1
        self.routes["issues/43/comments"].append({**approval_comment(self.plan), "body": "/slate revoke"})
        with self.assertRaisesRegex(ValueError, "BLOCKED"):
            self.check()

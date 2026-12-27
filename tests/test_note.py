"""Exercise the plugin from a consumer checkout, across separate processes."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class LocalNote(unittest.TestCase):
    def setUp(self):
        self.home = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.project = self.home / "a project"
        self.project.mkdir()
        self.env = {"PATH": os.environ["PATH"], "HOME": str(self.home),
                    "GIT_CONFIG_NOSYSTEM": "1", "PYTHONPATH": str(self.project)}
        self.git("init", "-q")
        self.path = self.project / ".slate/feature.md"
        self.rules = self.project / ".git/info/exclude"

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.project, env=self.env, text=True)

    def cli(self, *args, content=None, fail=None, cwd=None):
        proc = subprocess.run([sys.executable, "-IB", ROOT, "note", *args],
                              cwd=cwd or self.project, input=content, env=self.env,
                              capture_output=True, text=True, timeout=10)
        if fail:
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn(fail, proc.stderr)
            self.assertEqual(proc.stdout, "")
        else:
            self.assertEqual(proc.returncode, 0, proc.stderr)
        return proc.stdout

    def save(self, content, version="missing", **kwargs):
        result = self.cli("save", "--expect", version, "--exclude", content=content, **kwargs)
        return result.removeprefix("version: ").strip()

    def test_consent_required_and_no_setup_on_read(self):
        before = self.rules.read_bytes()
        self.assertEqual(self.cli("read"), "version: missing\nignored: no\n\n")
        self.cli("save", "--expect", "missing", content="# Plan", fail="must be ignored")
        self.save("  \n", fail="nonempty")
        self.assertEqual(before, self.rules.read_bytes())
        self.assertFalse(self.path.parent.exists())

    def test_round_trip_and_stale_session(self):
        self.rules.write_bytes(b"local.log")
        one = "# Chapters\n## v1\nC1 · Preserve the boundary.\nNext: try it.\n"
        v1 = self.save(one)
        self.assertEqual(self.cli("read"), f"version: {v1}\nignored: yes\n\n{one}")
        two = one + "## v2\nC2 · Remove cut chapters.\nNext: done.\n"
        v2 = self.save(two, v1)
        self.assertNotEqual(v1, v2)
        self.save("# Old session", v1, fail="note changed")
        self.save("# Other feature", fail="note changed")
        self.assertEqual(self.cli("read"), f"version: {v2}\nignored: yes\n\n{two}")
        self.assertEqual(self.rules.read_bytes(), b"local.log\n/.slate/feature.md\n")
        self.assertEqual(self.git("status", "--short", "-uall"), "")
        self.assertEqual(self.git("add", "--dry-run", "."), "")
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])
        if os.name == "posix":
            self.assertEqual(self.path.stat().st_mode & 0o777, 0o600)

    def test_preexisting_ignore_and_no_telemetry(self):
        (self.project / ".gitignore").write_text(".slate/\n")
        before = self.rules.read_bytes()
        self.cli("save", "--expect", "missing", content="# Local")
        self.assertEqual(self.path.read_text(), "# Local")
        self.assertEqual(before, self.rules.read_bytes())
        self.assertFalse((self.home / ".local/state/slate").exists())

    def test_resume_older_milestone_after_an_intervening_save(self):
        (self.project / ".gitignore").write_text(".slate/\n")
        before = self.rules.read_bytes()
        old = ("# Museum\n\n**Outcome** The guide sees the latest publication.\n"
               "## v1 · Ready to try\n- **C1** A saved tour opens.\n"
               "- **Evidence** C1 passed.\n- **Next** Connect the editor.\n")
        self.path.parent.mkdir()
        self.path.write_text(old)

        def read():
            header, body = self.cli("read").split("\n\n", 1)
            return header.splitlines()[0].removeprefix("version: "), body

        version, body = read()
        self.assertEqual(body, old)
        progress = (old + "\n## v2 · In progress\n- **Assignment** Finish local publishing.\n"
                    "- **C1** A saved tour opens.\n- **C2** Preview stays private.\n"
                    "- **Open** Separate accounts remain unverified.\n")
        self.cli("save", "--expect", version, content=progress)
        self.cli("save", "--expect", version, content=old + "Done", fail="note changed")
        current, body = read()
        self.assertEqual(body, progress)
        self.assertNotEqual(current, version)
        updated = body + "- **Evidence** C2 passed.\n- **Next** Check reopening.\n"
        self.cli("save", "--expect", current, content=updated)
        self.assertEqual(read()[1], updated)
        self.assertEqual(self.rules.read_bytes(), before)
        self.assertNotIn("feature.md", self.git("status", "--short", "-uall"))
        if os.name == "posix":
            self.assertEqual(self.path.stat().st_mode & 0o777, 0o600)

    def test_local_features_do_not_emit_events_after_opt_in(self):
        def metrics(action):
            return subprocess.check_output([sys.executable, "-IB", ROOT, "telemetry", action],
                                           env=self.env, cwd=self.project, text=True)

        metrics("local")
        before = metrics("inspect")
        self.assertIn("setup_completed", before)
        self.save("# Private decision")
        self.cli("read")
        self.save("# Stale", fail="note changed")
        self.assertEqual(metrics("inspect"), before)

    def test_exceptions_to_ignore_rule_are_respected(self):
        (self.project / ".gitignore").write_text("!/.slate/feature.md\n")
        self.save("# Private", fail="must be ignored")
        self.assertFalse(self.path.exists())

    def test_tracked_or_exposed_note_never_printed_or_replaced(self):
        self.path.parent.mkdir()
        self.path.write_text("existing content")
        self.cli("read", fail="not ignored")
        self.git("add", ".slate/feature.md")
        self.cli("read", fail="tracked")
        self.save("# New", fail="tracked")
        self.assertEqual(self.path.read_text(), "existing content")

    def test_directory_and_file_redirection_refused(self):
        self.path.parent.symlink_to(self.home, target_is_directory=True)
        self.save("# New", fail="unsafe")
        self.path.parent.unlink()
        self.path.parent.mkdir()
        self.path.symlink_to(self.home / "unexpected")
        self.save("# New", fail="unsafe")
        self.assertFalse((self.home / "unexpected").exists())
        self.path.unlink()
        self.rules.unlink()
        self.rules.symlink_to(self.home / "unexpected")
        self.save("# New", fail="unsafe")
        self.assertFalse((self.home / "unexpected").exists())

    def test_interrupted_writer_and_subdirectory(self):
        v1 = self.save("# Original")
        (self.path.parent / ".feature-write").mkdir()
        self.save("# Other", v1, fail=".feature-write")
        self.cli("read", cwd=self.path.parent, fail="checkout root")
        self.assertEqual(self.path.read_text(), "# Original")

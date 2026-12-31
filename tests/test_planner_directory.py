"""Offline checks for the public Claude Directory release procedure."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from planner import check_clients, directory, package


class PlannerDirectory(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.zip = self.home / "planner.zip"
        self.files = package.sources(package.ROOT)
        self.zip.write_bytes(package.archive(self.files))
        self.stage = self.home / "stage"
        directory.prepare(self.zip, self.stage)
        self.plugin = self.stage / "planner/plugin"
        self.entry = {"installPath": str(self.plugin), "version": package.VERSION + "-123456789abc"}

    def verify(self):
        check_clients.check_install("directory", self.entry, self.home, self.zip)

    def test_distribution_is_reproducible_and_preserves_the_release_skill(self):
        staged = {p.relative_to(self.plugin).as_posix(): p.read_bytes()
                  for p in self.stage.rglob("*") if p.is_file()}
        self.assertEqual(staged, directory.directory_files(self.zip))
        self.assertEqual(staged.keys(), self.files.keys())
        for name in (package.SKILL, package.ICON, "LICENSE"):
            self.assertEqual(staged[name], self.files[name])
        manifest = json.loads(staged[package.CLAUDE])
        self.assertEqual(manifest["version"], package.VERSION)
        for key in ("name", "displayName", "author"):
            self.assertEqual(manifest[key], json.loads(self.files[package.CLAUDE])[key])
        self.assertIn(b"Kingsframe retains no conversation content", staged["PRIVACY.md"])
        self.assertIn(b"GitHub issues are public", staged["SUPPORT.md"])
        for name, data in staged.items():
            if name not in (package.ICON, package.CLAUDE):
                self.assertNotIn(b"https://", data)
        with self.assertRaises(FileExistsError):
            directory.prepare(self.zip, self.stage)

    def test_wrong_release_input(self):
        for files in ({**self.files, package.SKILL: b"other"}, {**self.files, "extra": b"extra"}):
            self.zip.write_bytes(package.archive(files))
            with self.assertRaises(ValueError):
                directory.directory_files(self.zip)

    def test_identity_includes_the_publisher_url(self):
        live = json.loads(self.files[package.CLAUDE])
        candidate = json.loads((self.plugin / package.CLAUDE).read_text())
        directory.check_identity(candidate, live)
        del candidate["author"]["url"]
        with self.assertRaisesRegex(ValueError, "author"):
            directory.check_identity(candidate, live)

    def test_realistic_install_and_even_one_stale_file(self):
        (self.plugin / ".claude-directory-proof.json").write_text("{}")
        self.verify()
        self.entry["version"] = package.VERSION
        self.verify()
        (self.plugin / package.SKILL).write_text("other")
        with self.assertRaisesRegex(RuntimeError, "SKILL.md"):
            self.verify()

    def test_stale_version_unexpected_content_and_external_install(self):
        for version in ("0.6.0-be16b0ccb3f9", package.VERSION + "1", package.VERSION + "-preview"):
            self.entry["version"] = version
            with self.assertRaisesRegex(RuntimeError, "served"):
                self.verify()
        self.entry["version"] = package.VERSION
        (self.plugin / "extra").write_text("extra")
        with self.assertRaisesRegex(RuntimeError, "Unexpected"):
            self.verify()
        self.entry["installPath"] = str(package.ROOT / "plugin")
        with self.assertRaisesRegex(RuntimeError, "outside"):
            self.verify()

    def test_local_or_disabled_install_cannot_satisfy_public_check(self):
        for plugin, enabled in ((check_clients.ID, True), (check_clients.DIRECTORY_ID, False)):
            listing = json.dumps([dict(self.entry, id=plugin, enabled=enabled)])
            def fake_cli(args, **kwargs):
                if args[0] == "git":
                    Path("project").mkdir()
                return listing if "list" in args else ""

            with patch("subprocess.check_output", side_effect=fake_cli) as run:
                with self.assertRaisesRegex(RuntimeError, "Expected one enabled"):
                    check_clients.check_client("directory", None, self.zip)
                command = run.call_args_list[1]
                self.assertEqual(command.args[0], ("claude", "plugin", "install", check_clients.DIRECTORY_ID))
                env = command.kwargs["env"]
                self.assertEqual(Path(env["CLAUDE_CONFIG_DIR"]), Path(env["HOME"]) / ".claude")
                self.assertNotIn("ANTHROPIC_API_KEY", env)

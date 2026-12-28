"""Offline checks for packaging boundaries. No user settings, GitHub or network."""
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory
from unittest import TestCase
from zipfile import ZipFile

import package


class WebPackage(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.src = copytree(package.ROOT / "plugin", self.base / "source")
        self.output = self.base / "out"

    def build(self):
        return package.build(self.src, self.output)

    def test_only_plugin_files_ship(self):
        (self.src / "private-notes.txt").write_text("Private test data")
        (self.src / "skills/slate/.env").write_text("Example test setting")
        z, instructions = self.build()
        with ZipFile(z) as archive:
            self.assertIsNone(archive.testzip())
            self.assertEqual(archive.namelist(), [
                ".codex-plugin/plugin.json", ".app.json", "skills/slate/SKILL.md", "assets/slate.svg"
            ])
            for p in archive.namelist():
                self.assertEqual(archive.read(p), (self.src / p).read_bytes())
            body = archive.read("skills/slate/SKILL.md").decode().split("---\n", 2)[2].lstrip()
        self.assertTrue(instructions.read_text().endswith(body))
        self.assertNotIn("Private test data", instructions.read_text())

    def test_rebuild_uses_updated_skill_and_is_reproducible(self):
        before = [p.read_bytes() for p in self.build()]
        self.assertEqual(before, [p.read_bytes() for p in self.build()])
        with (self.src / "skills/slate/SKILL.md").open("a") as skill:
            skill.write("\nSample change.\n")
        after = [p.read_bytes() for p in self.build()]
        self.assertTrue(all(a != b for a, b in zip(before, after)))

    def test_reject_link_to_private_file(self):
        private = self.base / "other.txt"
        internal = self.src / "skills/slate/SKILL.md"
        internal.rename(private)
        internal.symlink_to(private)
        with self.assertRaises(ValueError):
            self.build()
        self.assertFalse(self.output.exists())

    def test_reject_other_app(self):
        app = self.src / ".app.json"
        app.write_text(app.read_text().replace(package.GITHUB_APP, "different-provider"))
        with self.assertRaises(ValueError):
            self.build()
        self.assertFalse(self.output.exists())

    def test_reject_missing_asset(self):
        (self.src / "assets/slate.svg").rename(self.base / "unavailable.svg")
        with self.assertRaises(ValueError):
            self.build()
        self.assertFalse(self.output.exists())

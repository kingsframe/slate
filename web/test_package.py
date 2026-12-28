"""Offline checks for packaging boundaries. No user settings, GitHub or network."""
import json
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

    def test_archive_advertises_the_four_web_workflows(self):
        zipped, _ = self.build()
        with ZipFile(zipped) as archive:
            plugin = json.loads(archive.read(".codex-plugin/plugin.json"))
            self.assertEqual(plugin["interface"].get("capabilities"), [
                "Plan features", "Preview reports", "Review GitHub issues", "Draft replies"
            ])

    def test_reject_missing_capabilities_before_writing(self):
        manifest = self.src / ".codex-plugin/plugin.json"
        data = json.loads(manifest.read_text())
        data["interface"].pop("capabilities", None)
        manifest.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "capabilities"):
            self.build()
        self.assertFalse(self.output.exists())

    def test_reject_malformed_capability_labels(self):
        manifest = self.src / ".codex-plugin/plugin.json"
        data = json.loads(manifest.read_text())
        for invalid in (None, "Read", [None], ["  "], ["A\nB"], ["x" * 121],
                        [str(n) for n in range(21)]):
            with self.subTest(invalid=invalid):
                data["interface"]["capabilities"] = invalid
                manifest.write_text(json.dumps(data))
                with self.assertRaisesRegex(ValueError, "capabilities"):
                    self.build()
                self.assertFalse(self.output.exists())

    def test_reject_missing_asset(self):
        (self.src / "assets/slate.svg").rename(self.base / "unavailable.svg")
        with self.assertRaises(ValueError):
            self.build()
        self.assertFalse(self.output.exists())

    def test_stable_package_cannot_ship_a_preview(self):
        manifest = self.src / ".codex-plugin/plugin.json"
        data = json.loads(manifest.read_text())
        zipped, _ = self.build()
        self.assertEqual(zipped.name, f"slate-web-{package.VERSION}.zip")
        original = zipped.read_bytes()
        data["version"] = "0.6.0-web.1"
        manifest.write_text(json.dumps(data))
        with self.assertRaises(ValueError):
            self.build()
        self.assertEqual(zipped.read_bytes(), original)
        self.assertEqual(list(self.output.glob("*.zip")), [zipped])

    def test_reject_unmarked_skill_preamble(self):
        skill = self.src / "skills/slate/SKILL.md"
        skill.write_text("Extra content\n" + skill.read_text())
        with self.assertRaises(ValueError):
            self.build()
        self.assertFalse(self.output.exists())

    def test_never_truncate_project_instructions(self):
        with (self.src / "skills/slate/SKILL.md").open("a") as skill:
            skill.write("extra example\n" * 600)
        with self.assertRaises(ValueError):
            self.build()
        self.assertFalse(self.output.exists())

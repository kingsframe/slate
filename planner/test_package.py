"""Exercise both build targets with copies of the actual planner."""
from hashlib import sha256
import json
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

import package


class Planner(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.src = copytree(package.ROOT / "plugin", self.root / "plugin")
        self.out = self.root / "dist"
        self.ui = self.root / "openai.json"
        self.ui.write_bytes((package.ROOT / "openai.json").read_bytes())

    def build(self):
        return package.build(self.root)

    def edit(self, path, **edits):
        data = json.loads(path.read_text())
        path.write_text(json.dumps({**data, **edits}))

    def reject(self):
        with self.assertRaises(ValueError):
            self.build()
        self.assertFalse(self.out.exists())

    def test_both_archives(self):
        self.build()
        shared = {"LICENSE", "README.md", "PRIVACY.md", "SUPPORT.md",
                  "assets/icon.png", "skills/plan-feature/SKILL.md"}
        for host, kind in (("openai", "codex"), ("claude", "claude")):
            with self.subTest(host=host):
                manifest = f".{kind}-plugin/plugin.json"
                with ZipFile(self.out / f"slate-planner-{host}-{package.VERSION}.zip") as z:
                    self.assertIsNone(z.testzip())
                    self.assertCountEqual(z.namelist(), shared | {manifest})
                    for name in shared:
                        self.assertEqual(z.read(name), (self.src / name).read_bytes())
                    meta = json.loads(z.read(manifest))
                    self.assertEqual(meta["license"], "MIT")
                    self.assertEqual(meta["version"], package.VERSION)
                    self.assertEqual(meta["name"], "slate-planner")
                    if host == "claude":
                        self.assertEqual(z.read(manifest), (self.src / manifest).read_bytes())
                    else:
                        ui = meta["interface"]
                        self.assertEqual(ui["displayName"], "Slate Feature Planner")
                        self.assertTrue(ui["capabilities"])
                        self.assertTrue(ui["privacyPolicyURL"].endswith("/PRIVACY.md"))
                        self.assertTrue(ui["supportURL"].endswith("/SUPPORT.md"))
                        self.assertEqual(ui["logo"], ui["composerIcon"])

    def test_release_docs_match_the_packaged_version_and_invocation(self):
        guide = (package.ROOT / "README.md").read_text()
        readme = (self.src / "README.md").read_text()
        privacy = (self.src / "PRIVACY.md").read_text()
        version = package.VERSION
        for host in ("openai", "claude"):
            self.assertIn(f"planner-v{version}/slate-planner-{host}-{version}.zip", guide)
        self.assertIn(f"tag `planner-v{version}`", guide)
        self.assertIn(f"Version {version}", readme)
        self.assertIn(f"/releases/tag/planner-v{version}", privacy)
        for prefix in ("/", "$"):
            self.assertIn(f"{prefix}{package.NAME}:plan-feature", readme)

    def test_installer_instructions_stay_outside_directory_packages(self):
        # Claude reviews all bundled text, even when a command is only an example.
        for name in (*package.SHARED, package.CLAUDE):
            if name == package.ICON:
                continue
            with self.subTest(name=name):
                text = (self.src / name).read_text()
                self.assertNotRegex(text, r"(?i)--plugin-dir|/releases/download/|"
                                          r"\b(?:claude|codex) plugin (?:add|install)\b|"
                                          r"\b(?:upload plugin|add zip file)\b")
        self.assertIn("separately connected GitHub", (self.src / "README.md").read_text())

    def test_repeatable_checksums_and_no_working_notes(self):
        self.build()
        sums = (self.out / "SHA256SUMS").read_bytes()
        (self.root / "scratch.md").write_text("private")
        self.build()
        self.assertEqual(sums, (self.out / "SHA256SUMS").read_bytes())
        self.assertEqual(len(sums.splitlines()), 2)
        for line in sums.decode().splitlines():
            digest, name = line.split()
            self.assertEqual(digest, sha256((self.out / name).read_bytes()).hexdigest())

    def test_catalogs_point_at_exact_packages(self):
        packages = self.build()
        directory = self.root / "local catalog"
        package.local_marketplace(directory, packages)
        for host, config in (("openai", ".agents/plugins"), ("claude", ".claude-plugin")):
            catalog = json.loads((directory / config / "marketplace.json").read_text())
            [entry] = catalog["plugins"]
            self.assertEqual(entry["name"]+"@"+catalog["name"], "slate-planner@slate-planner-local")
            source = entry["source"] if host == "claude" else entry["source"]["path"]
            with ZipFile(packages[host]) as z:
                for name in z.namelist():
                    self.assertEqual(z.read(name), (directory / source / name).read_bytes())
        with self.assertRaises(FileExistsError):
            package.local_marketplace(directory, packages)

    def test_no_overwrite_through_checksum_link(self):
        self.out.mkdir()
        target = self.root / "unrelated"
        target.write_text("keep me")
        (self.out / "SHA256SUMS").symlink_to(target)
        with self.assertRaises(ValueError):
            self.build()
        self.assertEqual(target.read_text(), "keep me")
        self.assertFalse(list(self.out.glob("*.zip")))

    def test_unknown_components_rejected(self):
        path = self.src / package.CLAUDE
        original = path.read_bytes()
        for key in ("apps", "mcpServers", "hooks", "requires_local_executor", "userConfig"):
            with self.subTest(key=key):
                self.edit(path, **{key: {}})
                self.reject()
                path.write_bytes(original)

    def test_openai_cannot_inject_fields(self):
        self.edit(self.ui, apps="./.app.json")
        self.reject()

    def test_extra_files_rejected(self):
        for name in (".app.json", ".mcp.json", ".env", "main.py", "skills/notes.txt"):
            p = self.src / name
            p.write_text("private")
            self.reject()
            p.unlink()

    def test_symlink_rejected(self):
        p = self.src / "LICENSE"
        p.rename(self.root / "license")
        p.symlink_to(self.root / "license")
        self.reject()

    def test_missing_mit_text(self):
        (self.src / "LICENSE").write_text("")
        self.reject()

    def test_missing_policy(self):
        (self.src / "PRIVACY.md").unlink()
        self.reject()

    def test_wrong_license_or_version(self):
        path = self.src / package.CLAUDE
        self.edit(path, license="other")
        self.reject()
        self.edit(path, license="MIT", version="0.6.0")
        self.reject()

    def test_broken_policy_url(self):
        self.edit(self.src / package.CLAUDE, privacyPolicyUrl="https://github.com/someone/else")
        self.reject()

    def test_field_limits(self):
        original = self.ui.read_bytes()
        for updates in (dict(shortDescription="x"*31), dict(capabilities=[""]),
                        dict(capabilities=None), dict(defaultPrompt=["Idea", " idea ", "Trial"]),
                        dict(defaultPrompt=["@external"]), dict(brandColor="#FFFFFF")):
            with self.subTest(updates=updates):
                self.edit(self.ui, **updates)
                self.reject()
                self.ui.write_bytes(original)

    def test_image_too_small_or_damaged(self):
        path = self.src / package.ICON
        original = path.read_bytes()
        path.write_bytes(original[:16] + (96).to_bytes(4, "big") * 2 + original[24:])
        self.reject()
        path.write_bytes(original[:36])
        self.reject()

    def test_missing_or_broken_skill(self):
        skill = self.src / package.SKILL
        skill.write_text("---\nname: something-else\n---\n")
        self.reject()


if __name__ == "__main__":
    unittest.main()

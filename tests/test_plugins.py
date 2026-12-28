"""Smoke-test the two catalogs and a clean project without any assistant CLI."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from scripts.check_skills import EXPECTED
from slate import __version__

ROOT = Path(__file__).resolve().parents[1]


class Plugins(unittest.TestCase):
    def test_catalogs_share_a_versioned_plugin(self):
        for manifest, catalog, source in (
            (".codex-plugin", ".agents/plugins", {"source": "local", "path": "./"}),
            (".claude-plugin", ".claude-plugin", "./"),
        ):
            with self.subTest(manifest=manifest):
                plugin = json.loads((ROOT / manifest / "plugin.json").read_text())
                market = json.loads((ROOT / catalog / "marketplace.json").read_text())
                self.assertEqual(plugin["name"], "slate")
                self.assertEqual(plugin["version"], __version__)
                self.assertEqual(market["name"], "kingsframe")
                [entry] = market["plugins"]
                self.assertEqual(entry["name"], plugin["name"])
                self.assertEqual(entry["source"], source)
                self.assertEqual(plugin.get("skills", "./skills/"), "./skills/")

    def test_router_reuses_every_workflow(self):
        router = (ROOT / "skills/slate/SKILL.md").read_text()
        self.assertLess(len(router.splitlines()), 150)
        routes = [(line.split("|")[1], line.split("|")[2].strip()) for line in router.splitlines()
                  if line.startswith("|") and "slate-" in line]
        self.assertCountEqual([skill for _, skill in routes], EXPECTED["codex"])
        self.assertCountEqual([skill for request, skill in routes if "Codex only" not in request],
                              EXPECTED["claude"])
        for _, skill in routes:
            self.assertTrue((ROOT / ".agents/skills" / skill / "SKILL.md").is_file())
        shared = ROOT / ".claude/skills"
        self.assertFalse((shared / "slate-feature").exists())
        for name in EXPECTED["claude"]:
            self.assertEqual((shared / name).resolve(), ROOT / ".agents/skills" / name)

    def test_runtime_uses_plugin_code_and_project_working_directory(self):
        with tempfile.TemporaryDirectory() as home:
            project = Path(home) / "another project"
            project.mkdir()
            (project / "slate.py").write_text("raise RuntimeError('wrong module')")
            env = {"PATH": os.environ["PATH"], "HOME": home, "PYTHONPATH": str(project)}
            cli = [sys.executable, "-IB", ROOT]
            subprocess.run(["git", "init", "-q"], cwd=project, env=env, check=True)
            note = subprocess.check_output([*cli, "note", "read"], cwd=project, env=env, text=True)
            self.assertIn("version: missing", note)
            self.assertFalse((project / ".slate").exists())
            run = subprocess.check_output(
                [*cli, "plan", ROOT / "examples/project.json",
                 "--draft", ROOT / "examples/draft.json"],
                cwd=project, env=env, text=True,
            )
            self.assertIn("## Desired outcome", run)
            self.assertTrue((project / ".slate/plan.json").is_file())
            self.assertFalse((Path(home) / ".local/state/slate").exists())


if __name__ == "__main__":
    unittest.main()

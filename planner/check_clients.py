"""Install the two ZIPs in disposable profiles and check discovery without a model call.

Run python3 -B -m planner.check_clients from the repository root.
"""
import argparse
from contextlib import chdir
import json
import os
from pathlib import Path
import subprocess
import tempfile
from zipfile import ZipFile

from planner import package
from scripts.check_skills import claude, codex

ID = "slate-planner@slate-planner-local"
SKILL = "slate-planner:plan-feature"


def check_client(host, catalog, archive):
    with tempfile.TemporaryDirectory(prefix="planner home ") as home, chdir(home):
        env = {"HOME": home, "CODEX_HOME": home, "PATH": os.environ["PATH"]}

        def run(*args):
            return subprocess.check_output(args, env=env, text=True, timeout=30)

        run("git", "init", "-q", "project")
        with chdir("project"):
            if host == "openai":
                run("codex", "plugin", "marketplace", "add", catalog)
                entry = json.loads(run("codex", "plugin", "add", ID, "--json"))
                root = Path(entry["installedPath"])
                names = codex(env)
            else:
                env.update(CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1", DISABLE_AUTOUPDATER="1",
                           ANTHROPIC_API_KEY="fixture", ANTHROPIC_BASE_URL="http://127.0.0.1:1")
                run("claude", "plugin", "install", package.NAME, "--marketplace", catalog)
                entries = json.loads(run("claude", "plugin", "list", "--json"))
                entry = next(x for x in entries if x["id"] == ID and x["enabled"])
                root = Path(entry["installPath"])
                names = claude(env, "user")
            if entry["version"] != package.VERSION or SKILL not in names:
                raise RuntimeError(f"{host}: planner version or discovery mismatch")
            with ZipFile(archive) as z:
                for path in z.namelist():
                    if (root / path).read_bytes() != z.read(path):
                        raise RuntimeError(f"{host}: installed file differs at {path}")
            if run("git", "status", "--porcelain") or Path(".slate").exists():
                raise RuntimeError(f"{host}: discovery changed the empty checkout")
        print(f"{host}: installed {SKILL} {package.VERSION}, all bundled files match")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", choices=["openai", "claude", "both"], default="both")
    target = parser.parse_args().target
    with tempfile.TemporaryDirectory(prefix="planner catalog ") as stage:
        catalog = Path(stage) / "plugins"
        packages = package.build()
        package.local_marketplace(catalog, packages)
        for host, archive in packages.items():
            if target in (host, "both"):
                check_client(host, catalog, archive)

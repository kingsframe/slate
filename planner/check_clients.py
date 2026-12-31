"""Check Planner in disposable profiles without a model call.

By default test both local ZIPs. Use --directory-zip for a live Claude Directory check.
"""
import argparse
from contextlib import chdir
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
from zipfile import ZipFile

from planner import package
from planner.directory import directory_files
from scripts.check_skills import claude, codex

ID = "slate-planner@slate-planner-local"
DIRECTORY_ID = "slate-feature-planner@anthropic-plugin-directory"
SKILL = "slate-planner:plan-feature"


def check_install(host, entry, home, archive):
    root = Path(entry["installedPath" if host == "openai" else "installPath"]).resolve()
    version = entry["version"]
    if host == "directory":
        if not root.is_relative_to(Path(home).resolve()):
            raise RuntimeError("Directory install is outside the disposable profile")
        if not re.fullmatch(re.escape(package.VERSION) + r"(?:-[0-9a-f]{7,40})?", version):
            raise RuntimeError(f"Claude Directory served {version}, expected {package.VERSION}")
        expected = directory_files(archive)
        paths = list(root.rglob("*"))
        files = {p.relative_to(root).as_posix() for p in paths if p.is_file()}
        # Claude adds its own proof alongside the publisher's files.
        if any(p.is_symlink() for p in paths) or files - {".claude-directory-proof.json"} != set(expected):
            raise RuntimeError("Unexpected or missing Claude Directory files")
    else:
        if version != package.VERSION:
            raise RuntimeError(f"{host}: planner version mismatch")
        with ZipFile(archive) as z:
            expected = {name: z.read(name) for name in z.namelist()}
    for name, content in expected.items():
        if (root / name).read_bytes() != content:
            raise RuntimeError(f"{host}: installed file differs at {name}")


def check_client(host, catalog, archive):
    with tempfile.TemporaryDirectory(prefix="planner home ") as home, chdir(home):
        env = {"HOME": home, "CODEX_HOME": home, "PATH": os.environ["PATH"]}

        def run(*args):
            timeout = 90 if host == "directory" else 30
            return subprocess.check_output(args, env=env, text=True, timeout=timeout)

        run("git", "init", "-q", "project")
        with chdir("project"):
            if host == "openai":
                run("codex", "plugin", "marketplace", "add", catalog)
                entry = json.loads(run("codex", "plugin", "add", ID, "--json"))
            else:
                env.update(CLAUDE_CONFIG_DIR=str(Path(home) / ".claude"),
                           CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1", DISABLE_AUTOUPDATER="1",
                           GIT_TERMINAL_PROMPT="0")
                if host == "directory":
                    run("claude", "plugin", "install", DIRECTORY_ID)
                else:
                    env.update(ANTHROPIC_API_KEY="fixture", ANTHROPIC_BASE_URL="http://127.0.0.1:1")
                    run("claude", "plugin", "install", package.NAME, "--marketplace", catalog)
                entries = json.loads(run("claude", "plugin", "list", "--json"))
                plugin_id = DIRECTORY_ID if host == "directory" else ID
                matches = [e for e in entries if e["id"] == plugin_id and e["enabled"]]
                if len(matches) != 1:
                    raise RuntimeError(f"Expected one enabled {plugin_id}, got {len(matches)}")
                entry = matches[0]
            check_install(host, entry, home, archive)
            names = codex(env) if host == "openai" else claude(env, "user")
            if SKILL not in names:
                raise RuntimeError(f"{host}: missing {SKILL}")
            if run("git", "status", "--porcelain") or Path(".slate").exists():
                raise RuntimeError(f"{host}: discovery changed the empty checkout")
        print(f"{host}: installed {SKILL} {entry['version']}, all bundled files match")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--target", choices=["openai", "claude", "both"], default="both")
    mode.add_argument("--directory-zip", type=Path,
                      help="install from Anthropic and compare with this verified Claude release ZIP")
    args = parser.parse_args()
    if args.directory_zip:
        check_client("directory", None, args.directory_zip.resolve(strict=True))
        raise SystemExit(0)
    with tempfile.TemporaryDirectory(prefix="planner catalog ") as stage:
        catalog = Path(stage) / "plugins"
        packages = package.build()
        package.local_marketplace(catalog, packages)
        for host, archive in packages.items():
            if args.target in (host, "both"):
                check_client(host, catalog, archive)

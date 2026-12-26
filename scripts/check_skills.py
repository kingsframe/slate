"""Check project skills or isolated marketplace installs. No prompts or model calls."""
import argparse
from contextlib import chdir
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading

SHARED = {"slate-" + word for word in "new triage plan work loop review list".split()}
EXPECTED = {"codex": SHARED | {"slate-feature"}, "claude": SHARED}


def codex(env):
    args = ["codex", "app-server", "--listen", "stdio://"]
    with subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          text=True, env=env) as proc:
        timer = threading.Timer(20, proc.kill)
        timer.start()
        try:
            def send(method, params, seq=None):
                msg = {"method": method, "params": params}
                if seq:
                    msg["id"] = seq
                print(json.dumps(msg), file=proc.stdin, flush=True)
                if seq:
                    for line in proc.stdout:
                        reply = json.loads(line)
                        if reply.get("id") == seq:
                            if "error" in reply:
                                raise RuntimeError(reply["error"])
                            return reply["result"]
                    raise RuntimeError("No reply from Codex")

            send("initialize", {"clientInfo": {"name": "slate-check", "version": "1"}}, 1)
            send("initialized", {})
            result = send("skills/list", {"cwds": [str(Path.cwd())], "forceReload": True}, 2)
            return {s["name"] for s in result["data"][0]["skills"] if s.get("enabled", True)}
        finally:
            timer.cancel()
            proc.terminate()


def claude(env, scope="project"):
    request = {"type": "control_request", "request_id": "1", "request": {"subtype": "initialize"}}
    args = ["claude", "-p", "--setting-sources", scope, "--input-format", "stream-json",
            "--output-format", "stream-json", "--verbose", "--strict-mcp-config",
            "--no-session-persistence", "--tools", ""]
    env.update(CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1",
               ANTHROPIC_API_KEY="fixture", ANTHROPIC_BASE_URL="http://127.0.0.1:1")
    raw = subprocess.check_output(args, input=json.dumps(request) + "\n",
                                  text=True, timeout=20, env=env)
    for line in raw.splitlines():
        message = json.loads(line)
        if message.get("type") == "control_response":
            return {c["name"] for c in message["response"]["response"]["commands"]}
    raise RuntimeError("No reply from Claude Code")


def check(name):
    with tempfile.TemporaryDirectory() as home:
        env = {"PATH": os.environ["PATH"], "HOME": home, "CODEX_HOME": home}
        found = {"codex": codex, "claude": claude}[name](env)
    # In the plugin source tree, Codex namespaces the project skills too.
    expected = EXPECTED[name]
    skills = {skill.removeprefix("slate:") for skill in found}
    missing = expected - skills
    if missing:
        raise SystemExit(f"{name}: missing {sorted(missing)}")
    unexpected = {skill for skill in skills - expected if skill.startswith("slate-")}
    if unexpected:
        raise SystemExit(f"{name}: unexpected {sorted(unexpected)}")
    print(f"{name}: found all {len(expected)} Slate skills")


def check_plugin(name):
    """Install from this checkout, then discover and run from another directory."""
    source = Path(__file__).resolve().parents[1]
    with tempfile.TemporaryDirectory(prefix="slate check ") as home, chdir(home):
        env = {"PATH": os.environ["PATH"], "HOME": home, "CODEX_HOME": home}

        def run(*args):
            return subprocess.check_output(args, env=env, text=True, timeout=30)

        if name == "codex":
            run("codex", "plugin", "marketplace", "add", source)
            data = run("codex", "plugin", "add", "slate@kingsframe", "--json")
            root = Path(json.loads(data)["installedPath"])
            found = codex(env)
        else:
            env.update(CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1",
                       ANTHROPIC_API_KEY="fixture", ANTHROPIC_BASE_URL="http://127.0.0.1:1")
            run("claude", "plugin", "install", "slate", "--marketplace", source)
            plugins = json.loads(run("claude", "plugin", "list", "--json"))
            root = next(Path(p["installPath"]) for p in plugins if p["id"] == "slate@kingsframe")
            found = claude(env, "user")

        if "slate:slate" not in found:
            raise SystemExit(f"{name}: missing Slate plugin command")
        expected = EXPECTED[name]
        files = [Path(f".{name}-plugin/plugin.json"), Path("skills/slate/SKILL.md"), Path("__main__.py")]
        for skill in expected:
            folder = Path(".agents/skills") / skill
            files.append(folder / "SKILL.md")
            if name == "codex":
                files.append(folder / "agents/openai.yaml")
        files.extend(p.relative_to(source) for p in (source / "slate").glob("*.py"))
        for rel in files:
            if not (root / rel).is_file() or (root / rel).read_bytes() != (source / rel).read_bytes():
                raise SystemExit(f"{name}: missing or stale plugin file {rel}")
        if name == "codex":
            run("git", "init", "-q", "project")
            with chdir("project"):
                note = run(sys.executable, "-IB", root, "note", "read")
                if not note.startswith("version: missing\n") or Path(".slate").exists():
                    raise SystemExit("codex: expected a read-only check of a missing note")
        if "Mode: off" not in run(sys.executable, "-IB", root, "telemetry", "status"):
            raise SystemExit(f"{name}: expected telemetry off in a fresh install")
        if "Target missed" not in run(sys.executable, "-IB", root, "demo"):
            raise SystemExit(f"{name}: plugin demo failed")
        print(f"{name}: found slate:slate with {len(expected)} workflows, offline demo passed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", choices=["codex", "claude", "both"], default="both")
    parser.add_argument("--plugins", action="store_true", help="test native marketplace installs")
    args = parser.parse_args()
    target = args.target
    for name in ("codex", "claude") if target == "both" else (target,):
        if args.plugins:
            check_plugin(name)
        else:
            check(name)

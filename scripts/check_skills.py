"""Ask installed CLIs to list project skills. No prompts or model calls."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile
import threading

EXPECTED = {"slate-" + word for word in "new triage plan work loop review list".split()}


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


def claude(env):
    request = {"type": "control_request", "request_id": "1", "request": {"subtype": "initialize"}}
    args = ["claude", "-p", "--setting-sources", "project", "--input-format", "stream-json",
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
    missing = EXPECTED - found
    if missing:
        raise SystemExit(f"{name}: missing {sorted(missing)}")
    print(f"{name}: found all {len(EXPECTED)} Slate skills")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", choices=["codex", "claude", "both"], default="both")
    target = parser.parse_args().target
    for name in ("codex", "claude") if target == "both" else (target,):
        check(name)

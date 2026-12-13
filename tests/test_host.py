"""Real Centaur Python subprocess, simulated Rust control plane and model."""
import json
import os
from pathlib import Path
import select
import subprocess
import sys
import unittest

from slate.__main__ import EXAMPLES, load
from slate.core import make_plan

ROOT = EXAMPLES.parent
HOST = os.environ.get("CENTAUR_HOST")


@unittest.skipUnless(HOST, "set CENTAUR_HOST to services/workflow-python/workflow_host.py")
class Host(unittest.TestCase):
    def run_host(self, params, replies):
        env = {"PATH": os.environ["PATH"], "WORKFLOW_DIRS": str(ROOT / "workflows")}
        start = {"type": "workflow.start", "run_id": "run1", "task_id": "task1",
                 "workflow_name": "slate_cycle", "input": params}
        messages = []
        with subprocess.Popen([sys.executable, "-I", "-c",
                "import runpy,sys; sys.path.insert(0,sys.argv[1]); "
                "runpy.run_path(sys.argv[2],run_name='__main__')",
                str(Path(HOST).resolve().parent), str(Path(HOST).resolve())],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                env=env, text=True, cwd=Path(HOST).resolve().parent) as child:
            try:
                request = start
                for _ in range(6):
                    print(json.dumps(request), file=child.stdin, flush=True)
                    self.assertTrue(select.select([child.stdout], [], [], 8)[0], "host timeout")
                    msg = json.loads(child.stdout.readline())
                    if msg["type"] == "workflow.result":
                        return messages, msg["result"]
                    self.assertIn(msg["type"], replies, msg)
                    messages.append(msg)
                    request = {"type": "ctx.response", "request_id": msg["request_id"],
                               "ok": True, "value": replies[msg["type"]]}
                self.fail("host did not finish")
            finally:
                if child.poll() is None:
                    child.kill()

    def test_discovery(self):
        path = Path(HOST).resolve().parent
        raw = subprocess.check_output([sys.executable, "-c",
            "import workflow_host,json,sys; print(json.dumps(workflow_host.discovery_payload(sys.argv[1])))",
            str(ROOT / "workflows")], cwd=path, env={"PATH": os.environ["PATH"]}, timeout=8)
        items = json.loads(raw)["workflows"]
        self.assertEqual([("slate_cycle", ["admin", "console"])],
                         [(i["workflow_name"], i["starters"]) for i in items])

    def test_plan_then_review_in_fresh_host(self):
        p, d = load(EXAMPLES / "project.json"), load(EXAMPLES / "draft.json")
        turns, plan = self.run_host({"op": "plan", "project": p}, {
            "ctx.agent_turn": {"result_text": json.dumps(d), "status": "completed"}})
        self.assertEqual(make_plan(p, d), plan)
        self.assertIn(p["report"], turns[0]["args"]["text"])
        args = {"op": "review", "plan": plan, "release": {"at": "2026-10-01T00:00:00Z"}}
        replies = {"ctx.sleep_until": None, "ctx.event.wait": load(EXAMPLES / "sample.json")}
        trace, result = self.run_host(args, replies)
        self.assertEqual([m["type"] for m in trace], ["ctx.sleep_until", "ctx.event.wait"])
        self.assertEqual(trace[0]["wake_at"], "2026-10-31T00:00:00+00:00")
        self.assertEqual(trace[1]["event_type"], "slate.observed")
        self.assertEqual(trace[1]["correlation_id"], "run1")
        self.assertEqual(result["verdict"], "Target missed")
        self.assertEqual(self.run_host(args, replies)[1], result)

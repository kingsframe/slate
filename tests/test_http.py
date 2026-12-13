"""Exercise real HTTP encoding over loopback, without accounts or models."""
import io
import json
import os
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from unittest.mock import patch

from slate import centaur, ollama
from slate.__main__ import EXAMPLES, load


class API(unittest.TestCase):
    def test_centaur_wire(self):
        seen = []

        class Handler(BaseHTTPRequestHandler):
            def reply(self, obj):
                self.send_response(200)
                self.end_headers()
                self.wfile.write(json.dumps(obj).encode())

            def log_message(self, *args):
                pass

            def do_POST(self):
                seen.append((self.path, self.headers["Authorization"],
                             json.load(io.BytesIO(self.rfile.read(int(self.headers["Content-Length"]))))))
                self.reply({"run_id": "abc"})

            def do_GET(self):
                seen.append(self.path)
                if len(seen) == 2:
                    self.reply({"run": {"status": "sleeping"}})
                else:
                    self.reply({"run": {"status": "completed", "result": {"output": "ok"}}})

        with HTTPServer(("127.0.0.1", 0), Handler) as server:
            url = "http://127.0.0.1:" + str(server.server_port)
            worker = threading.Thread(target=server.serve_forever, daemon=True)
            worker.start()
            try:
                with patch.dict(os.environ, CENTAUR_API_URL=url, CENTAUR_API_TOKEN="test"):
                    run = centaur.start({"op": "review"})
                    self.assertEqual(centaur.observe(run, {"value": 2}), "ok")
            finally:
                server.shutdown()
                worker.join()
        self.assertEqual(seen[0][:2], ("/api/workflows/runs", "Bearer test"))
        self.assertEqual(seen[0][2]["workflow_name"], "slate_cycle")
        self.assertEqual(seen[1], "/api/workflows/runs/abc")
        self.assertEqual(seen[2], ("/api/workflows/events", "Bearer test", {
            "event_type": "slate.observed", "correlation_id": "abc", "payload": {"value": 2}}))

    def test_ollama_payload(self):
        expected = load(EXAMPLES / "draft.json")
        with patch.object(ollama, "build_opener") as client:
            client.return_value.open.return_value = io.StringIO(json.dumps(
                {"response": json.dumps(expected)}))
            self.assertEqual(ollama.draft(load(EXAMPLES / "project.json"), "model"), expected)
            request = client.return_value.open.call_args.args[0]
            self.assertEqual(request.full_url, "http://127.0.0.1:11434/api/generate")
            self.assertEqual(set(json.loads(request.data)["format"]["required"]), set(expected))

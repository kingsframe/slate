"""Check the local Ollama request, without a server or model."""
import io
import json
import unittest
from unittest.mock import patch

from slate import ollama
from slate.__main__ import EXAMPLES, load


class API(unittest.TestCase):
    def test_ollama_payload(self):
        expected = load(EXAMPLES / "draft.json")
        with patch.object(ollama, "build_opener") as client:
            client.return_value.open.return_value = io.StringIO(json.dumps(
                {"response": json.dumps(expected)}))
            self.assertEqual(ollama.draft(load(EXAMPLES / "project.json"), "model"), expected)
            request = client.return_value.open.call_args.args[0]
            self.assertEqual(request.full_url, "http://127.0.0.1:11434/api/generate")
            self.assertEqual(set(json.loads(request.data)["format"]["required"]), set(expected))

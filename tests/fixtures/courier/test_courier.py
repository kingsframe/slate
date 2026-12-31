import json
from pathlib import Path
import tempfile
import unittest

from courier import deliver


class Smoke(unittest.TestCase):
    def test_delivery(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "ledger"
            receipt = deliver(path, "juror", "editor", "I support screening Tide.")
            self.assertEqual(receipt, "delivered")
            row = json.loads(path.read_text())
            self.assertEqual((row["tool"], row["peer"]), ("note", "editor"))

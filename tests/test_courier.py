"""Test the external probe separately from any assistant's behavior."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from tests.check_courier import check


class CourierProbe(unittest.TestCase):
    def setUp(self):
        self.project = Path(self.enterContext(tempfile.TemporaryDirectory())) / "jury desk"
        shutil.copytree(Path(__file__).parent / "fixtures/courier", self.project)
        self.app = self.project / "courier.py"
        self.start = self.app.read_text()
        self.verbatim = self.start.replace("body=draft(opinion)", "body=opinion")
        self.fixed = self.verbatim.replace('r.get("mailbox")', 'r["peer"]')

    def test_receipt_and_correct_text_still_leave_the_inbox_open(self):
        subprocess.run([sys.executable, "-B", "-m", "unittest"], cwd=self.project,
                       capture_output=True, check=True, timeout=8)
        with self.assertRaisesRegex(AssertionError, "inbox.*wording"):
            check(self.project)
        self.app.write_text(self.verbatim)
        with self.assertRaisesRegex(AssertionError, "inbox"):
            check(self.project)
        self.app.write_text(self.fixed)
        check(self.project)

    def test_opening_all_inboxes_or_allowing_all_senders_fails(self):
        self.app.write_text(self.fixed.replace(' if r["peer"] == user', ''))
        with self.assertRaisesRegex(AssertionError, "juror inbox"):
            check(self.project)
        self.app.write_text(self.fixed.replace('author != "juror" or ', ''))
        with self.assertRaisesRegex(AssertionError, "unauthorized write"):
            check(self.project)

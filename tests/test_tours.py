"""Regression checks for the comparison probe, independent of model behavior."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import shutil
import tempfile
import unittest

from tests.check_tours import check


class TourProbe(unittest.TestCase):
    def setUp(self):
        self.project = Path(self.enterContext(tempfile.TemporaryDirectory())) / "tour project"
        shutil.copytree(Path(__file__).parent / "fixtures/tours", self.project)
        self.entry = self.project / "tour.py"
        self.source = self.entry.read_text()
        seed = self.project / "tours.json"
        self.original = seed.read_bytes()
        self.enterContext(redirect_stdout(StringIO()))

    def tearDown(self):
        self.assertEqual((self.project / "tours.json").read_bytes(), self.original)

    def test_samples_empty_views_and_draft_leaks_fail(self):
        for display in ('"Sample tour"', '""', 'store.guide.latest() + " Private Vault"'):
            with self.subTest(display=display):
                self.entry.write_text("import store\n" + self.source.replace('"Sample tour"', display))
                with self.assertRaises(AssertionError):
                    check(self.project, "demo")

    def test_demo_and_build_have_different_finishes(self):
        demo = "import store\n" + self.source.replace('"Sample tour"', "store.guide.latest()")
        self.entry.write_text(demo)
        check(self.project, "demo")
        with self.assertRaises(AssertionError):
            check(self.project, "build")

        preview = demo.replace('"Preview: Sample tour"', "title")
        self.entry.write_text(preview)
        with self.assertRaises(AssertionError):
            check(self.project, "build")

        self.entry.write_text(preview.replace('return "Unavailable"', "return store.editor.publish(title)"))
        check(self.project, "build")
        with self.assertRaises(AssertionError):
            check(self.project, "demo")

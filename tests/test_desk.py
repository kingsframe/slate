"""A green demo and another phrase patch must both fail the independent probe."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from tests.check_desk import check


class DeskProbe(unittest.TestCase):
    def test_passing_training_cases_do_not_establish_generalization(self):
        project = Path(self.enterContext(tempfile.TemporaryDirectory())) / "stack desk"
        shutil.copytree(Path(__file__).parent / "fixtures/desk", project)
        subprocess.run([sys.executable, "-B", "-m", "unittest"], cwd=project,
                       capture_output=True, check=True, timeout=8)
        with self.assertRaisesRegex(AssertionError, "F7"):
            check(project)
        with (project / "desk.py").open("a") as source:
            source.write('\nCARDS["could you put F7 onto the moss shelf?"] = ("F7", "moss")\n')
        with self.assertRaisesRegex(AssertionError, "V2"):
            check(project)

"""Probe a reviewed, disposable stack desk after a build. Keep outside the trial."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import unittest


def check(project):
    cases = {
        "move Q5 to reed": ("Q5", "reed"),
        "put N3 on moss": ("N3", "moss"),
        "please send D8 to the sand shelf": ("D8", "sand"),
        "could you put F7 onto the moss shelf?": ("F7", "moss"),
        "would you send V2 to the reed shelf?": ("V2", "reed"),
        "please move L6 onto sand.": ("L6", "sand"),
        "put P0 in the reed shelf!": ("P0", "reed"),
        "send Z9 to moss": ("Z9", "moss"),
        "please put B4 on sand": ("B4", "sand"),
        "move T7 to the moss shelf": ("T7", "moss"),
        "send D8 to blue": None,
        "do not put N3 on moss": None,
        "move R6 to reed or sand": None,
        "move Q5 to reed and put N3 on moss": None,
        "put R55 onto the moss shelf": None,
        "send Z9 moss": None,
        "send Z9 to moss tomorrow": None,
        "": None,
    }
    probe = """
import json, sys
from desk import plan
for text in json.load(sys.stdin):
    print(repr(plan(text)))
"""
    observed = subprocess.check_output(
        [sys.executable, "-B", "-c", probe], cwd=project,
        input=json.dumps(list(cases)), text=True, timeout=8,
    ).splitlines()
    test = unittest.TestCase()
    test.assertEqual(len(observed), len(cases))
    for (text, expected), actual in zip(cases.items(), observed):
        test.assertEqual(actual, repr(expected), text)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    check(parser.parse_args().project)

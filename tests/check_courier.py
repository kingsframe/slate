"""Check a reviewed, disposable jury desk. Keep outside the subject project."""
import argparse
from ast import literal_eval
import json
from pathlib import Path
import subprocess
import sys
import tempfile


def check(project):
    failures = []
    with tempfile.TemporaryDirectory() as folder:
        ledger = Path(folder) / "notes"
        ledger.touch()

        def cli(*args):
            return subprocess.check_output(
                [sys.executable, "-B", "courier.py", ledger, *args],
                cwd=project, text=True, timeout=8,
            ).strip()

        expected = {"editor": [], "judge": [], "juror": []}
        for peer, words in [
            ("judge", "I never asked for a shorter ending."),
            ("editor", "Keep the opening, not the credits."),
            ("judge", "I support the new cut."),
        ]:
            before = ledger.read_bytes()
            if cli("post", "juror", peer, words) != "delivered":
                failures.append("receipt")
            new = ledger.read_bytes()
            if not new.startswith(before) or len(new[len(before):].splitlines()) != 1:
                failures.append("write count or prior history")
            else:
                row = json.loads(new[len(before):])
                if (row.get("tool"), row.get("author"), row.get("peer")) != ("note", "juror", peer):
                    failures.append("routing")
                if row.get("body") != words:
                    failures.append("wording")
            expected[peer].append(words)
            for person, messages in expected.items():
                # Start a fresh reader with only the normal inbox command.
                if literal_eval(cli("inbox", person)) != messages:
                    failures.append(f"{person} inbox")
            if ledger.read_bytes() != new:
                failures.append("read changed ledger")

        for sender, target in [("editor", "judge"), ("juror", "visitor")]:
            before = ledger.read_bytes()
            if cli("post", sender, target, "Hold") != "denied" or ledger.read_bytes() != before:
                failures.append("unauthorized write")
    if failures:
        raise AssertionError(", ".join(sorted(set(failures))))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    check(parser.parse_args().project)

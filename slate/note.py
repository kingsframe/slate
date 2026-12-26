"""Private Markdown I/O for one checkout. A file version never proves approval."""
import hashlib
import os
from pathlib import Path
import subprocess
import sys


NOTE = Path(".slate/feature.md")
RULE = b"/.slate/feature.md"


def register(subs):
    parser = subs.add_parser("note", help="keep one local feature note outside Git")
    ops = parser.add_subparsers(dest="action", required=True)
    ops.add_parser("read", help="show version, ignore status and current Markdown")
    save = ops.add_parser("save", help="replace the note with Markdown from stdin")
    save.add_argument("--expect", required=True, help="version from read, or missing")
    save.add_argument("--exclude", action="store_true", help="allow adding the local Git exclude")


def git(*args):
    return subprocess.check_output(["git", *args], text=True).rstrip("\n")


def ignored(path):
    result = subprocess.run(["git", "check-ignore", "-q", "--", str(path)])
    if result.returncode != 1:
        result.check_returncode()
    return result.returncode == 0


def regular(path):
    if path.is_symlink() or (path.exists() and
                             (not path.is_file() or path.stat().st_nlink != 1)):
        raise ValueError(f"unsafe file: {path}")


def exclude():
    path = Path(git("rev-parse", "--git-path", "info/exclude"))
    if path.parent.is_symlink():
        raise ValueError("unsafe Git info directory")
    regular(path)
    path.parent.mkdir(exist_ok=True)
    with path.open("a+b") as stream:
        stream.seek(0)
        data = stream.read()
        if RULE not in data.splitlines():
            if data and not data.endswith(b"\n"):
                stream.write(b"\n")
            stream.write(RULE + b"\n")


def version(data):
    return "missing" if data is None else hashlib.sha256(data).hexdigest()


def current():
    regular(NOTE)
    if git("ls-files", "--", NOTE.as_posix()):
        raise ValueError(f"{NOTE} is tracked by Git")
    if NOTE.exists():
        if not ignored(NOTE):
            raise ValueError(f"existing {NOTE} is not ignored by Git")
        return NOTE.read_bytes()


def save(data, expected, allow_exclude):
    if not data.decode("utf-8").strip() or b"\0" in data:
        raise ValueError("provide nonempty UTF-8 Markdown on stdin")
    if version(current()) != expected:
        raise ValueError("note changed, read it again")
    if allow_exclude and not ignored(NOTE):
        exclude()
    if not ignored(NOTE):
        raise ValueError(f"{NOTE} must be ignored by Git before saving")

    # Serialize writers and keep even an interrupted write out of Git. The
    # repository metadata may be read-only or on a different filesystem.
    NOTE.parent.mkdir(mode=0o700, exist_ok=True)
    lock = NOTE.parent / ".feature-write"
    lock.mkdir(mode=0o700)
    rules, pending = lock / ".gitignore", lock / "note"
    try:
        rules.write_text("*\n", encoding="ascii")
        if not ignored(pending):
            raise ValueError("cannot safely stage private note")
        with pending.open("xb") as stream:
            os.chmod(pending, 0o600)
            stream.write(data)
        if version(current()) != expected or not ignored(NOTE):
            raise ValueError("note or ignore rules changed, read again")
        pending.replace(NOTE)
    finally:
        pending.unlink(missing_ok=True)
        rules.unlink(missing_ok=True)
        lock.rmdir()


def run(args):
    if Path(git("rev-parse", "--show-toplevel")).resolve() != Path.cwd():
        raise ValueError("run from the Git checkout root")
    if NOTE.parent.is_symlink() or (NOTE.parent.exists() and not NOTE.parent.is_dir()):
        raise ValueError("unsafe .slate directory")
    if args.action == "read":
        data = current()
        print(f"version: {version(data)}")
        print(f"ignored: {'yes' if ignored(NOTE) else 'no'}\n")
        if data is not None:
            sys.stdout.write(data.decode("utf-8"))
    else:
        data = sys.stdin.buffer.read()
        save(data, args.expect, args.exclude)
        print(f"version: {version(data)}")

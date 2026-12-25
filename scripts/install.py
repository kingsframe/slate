"""Copy Slate into a target checkout. Safe to repeat on an unchanged install."""
import argparse
from pathlib import Path
import subprocess
import sys

SOURCE = Path(__file__).resolve().parents[1]
RUNTIME = ".slate-tools"


def files(source, target):
    """Keep the installed checkout self-contained, including on Windows."""
    for app in ("codex", "claude") if target == "both" else (target,):
        base = Path(".agents" if app == "codex" else ".claude") / "skills"
        # Use each assistant's skill names, then read the originals without following symlinks.
        for entry in sorted((source / base).glob("slate-*")):
            folder = source / ".agents/skills" / entry.name
            md = (folder / "SKILL.md").read_text(encoding="utf-8")
            yield base / folder.name / "SKILL.md", md.replace("python3 -m slate", "python3 .slate-tools")
            if app == "codex":
                ui = Path("agents/openai.yaml")
                yield base / folder.name / ui, (folder / ui).read_text(encoding="utf-8")
    yield Path(".slate/.gitignore"), "*\n!.gitignore\n"
    yield Path(RUNTIME, ".gitignore"), "__pycache__/\n"
    # Make the CLI importable without installing a package in the target project.
    yield Path(RUNTIME, "__main__.py"), 'import runpy\nrunpy.run_module("slate", run_name="__main__")\n'
    for pattern in ("slate/*.py", "examples/*.json"):
        for path in sorted(source.glob(pattern)):
            if path.name in ("centaur.py", "ollama.py"):
                continue
            yield RUNTIME / path.relative_to(source), path.read_text(encoding="utf-8")


def install(root, target="both", dry_run=False):
    root = root.resolve()
    if root == SOURCE:
        raise ValueError("Slate already includes both sets of skills")
    top = subprocess.check_output(["git", "-C", str(root), "rev-parse", "--show-toplevel"],
                                  text=True).strip()
    if Path(top).resolve() != root:
        raise ValueError("specify the target repository root")
    pending = []
    for rel, content in files(SOURCE, target):
        path = root / rel
        for part in (path, *path.parents):
            if part == root:
                break
            if part.is_symlink() or (part != path and part.exists() and not part.is_dir()):
                raise ValueError(f"refusing unsafe destination {part}")
        if path.exists():
            if not path.is_file() or path.read_text(encoding="utf-8") != content:
                raise ValueError(f"conflict in {rel}, no changes made")
        else:
            pending.append((path, content))
    for path, content in pending:
        print(path.relative_to(root))
        if not dry_run:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("x", encoding="utf-8") as stream:
                stream.write(content)
    print(f"{len(pending)} files {'to add' if dry_run else 'added'}")
    return len(pending)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path)
    parser.add_argument("--target", choices=["both", "codex", "claude"], default="both")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    try:
        install(args.repo, args.target, args.dry_run)
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit(f"install: {exc}")

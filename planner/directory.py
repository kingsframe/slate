"""Prepare a Claude Directory source tree from a verified Planner release ZIP."""
import argparse
import json
from pathlib import Path
import re
import subprocess
from zipfile import ZipFile

from planner import package


def directory_files(archive):
    """Keep the skill intact. The publisher listing carries the external links."""
    files = package.sources(package.ROOT)
    with ZipFile(archive) as z:
        if sorted(z.namelist()) != sorted(files):
            raise ValueError("Expected a complete Claude Planner ZIP")
        for name, data in files.items():
            if z.read(name) != data:
                raise ValueError(f"Release ZIP differs from this checkout at {name}")

    meta = json.loads(files[package.CLAUDE])
    if meta["name"] != package.NAME or meta["version"] != package.VERSION:
        raise ValueError("Unexpected Planner identity or version")
    for key in ("repository", "homepage", "documentationUrl", "supportUrl", "privacyPolicyUrl"):
        del meta[key]
    files[package.CLAUDE] = (json.dumps(meta, indent=2, ensure_ascii=False) + "\n").encode()

    # These are the simple inline links used in the three bundled guides.
    for name in ("README.md", "PRIVACY.md", "SUPPORT.md"):
        text = re.sub(r"\[([^\]\n]+)\]\(https://[^()\s]+\)", r"\1", files[name].decode())
        if name == "README.md":
            text = text.replace("Privacy · Help and troubleshooting · MIT license",
                                "MIT license. See the directory listing for privacy and support links.")
            text = text.replace(" In Codex, select `$slate-planner:plan-feature`.", "")
        elif name == "SUPPORT.md":
            text = text.replace("For help with either edition, open a GitHub issue for Kingsframe or search existing reports.",
                                "On GitHub, open Issues in the kingsframe/slate repository to search reports or request help.")
        files[name] = text.encode()

    for name in (package.SKILL, "README.md", "PRIVACY.md", "SUPPORT.md"):
        if re.search(rb"https?://|\]\(|```", files[name], re.I):
            raise ValueError(f"Review links or code blocks in {name} before submission")
    return files


def check_identity(candidate, live):
    # The directory compares the entire author object, including its URL.
    for key in ("name", "displayName", "author"):
        if candidate[key] != live[key]:
            raise ValueError(f"Planner {key} differs from the live directory listing")


def prepare(archive, destination, live_tag=None):
    files = directory_files(archive)
    if live_tag:
        path = f"refs/tags/{live_tag}:planner/plugin/{package.CLAUDE}"
        live = subprocess.check_output(["git", "show", path], cwd=package.ROOT)
        check_identity(json.loads(files[package.CLAUDE]), json.loads(live))
    destination.mkdir(parents=True, exist_ok=False)
    for name, data in files.items():
        path = destination / "planner/plugin" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="verified slate-planner-claude release ZIP")
    parser.add_argument("destination", type=Path, help="new directory for the distribution tree")
    parser.add_argument("--live-tag", help="compare identity with the tag currently serving in Claude")
    args = parser.parse_args()
    prepare(args.archive, args.destination, args.live_tag)

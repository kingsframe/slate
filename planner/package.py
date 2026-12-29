"""Build the two skills-only Slate Feature Planner ZIPs, offline with Python 3.11+."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import struct
import unicodedata
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent
VERSION = "0.6.0"
NAME = "slate-planner"
REPO = "https://github.com/kingsframe/slate"
CLAUDE = ".claude-plugin/plugin.json"
OPENAI = ".codex-plugin/plugin.json"
SKILL = "skills/plan-feature/SKILL.md"
ICON = "assets/icon.png"
SHARED = (SKILL, ICON, "LICENSE", "README.md", "PRIVACY.md", "SUPPORT.md")
BASIC = ("name", "version", "description", "author", "license", "repository", "homepage", "keywords")


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def line(value, limit):
    return (isinstance(value, str) and value.strip() and value.isprintable()
            and len(value) <= limit)


def contrast(color, background):
    def luminance(rgb):
        check(re.fullmatch("#[0-9A-Fa-f]{6}", rgb), "Invalid brand color")
        channels = [int(rgb[i:i+2], 16) / 255 for i in (1, 3, 5)]
        linear = [c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4 for c in channels]
        return sum(x*y for x, y in zip(linear, (.2126, .7152, .0722)))
    a, b = sorted((luminance(color), luminance(background)))
    return (b+.05)/(a+.05)


def sources(root):
    folder = root / "plugin"
    children = list(folder.rglob("*"))
    check(not any(p.is_symlink() for p in [folder, root/"openai.json", *children]),
          "No links in planner sources")
    check({p.relative_to(folder).as_posix() for p in children if not p.is_dir()}
          == set(SHARED) | {CLAUDE}, "Unexpected or missing plugin files")
    files = {}
    for name in (*SHARED, CLAUDE):
        path = folder / name
        limit = 2_000_000 if name == ICON else 256 * 1024
        check(path.is_file() and 0 < path.stat().st_size < limit, f"Invalid file: {name}")
        files[name] = path.read_bytes()
        if name != ICON:
            check(files[name].decode("utf-8").strip(), f"Empty file: {name}")

    icon = files[ICON]
    check(icon.startswith(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR")
          and icon.endswith(b"\x00\x00\x00\x00IEND\xaeB`\x82"), "Expected a complete PNG")
    w, h = struct.unpack(">II", icon[16:24])
    check(w == h and 512 <= w <= 2048, "Expected a square 512–2048 px icon")
    check(files["LICENSE"].startswith(b"MIT License\n") and
          b"Permission is hereby granted" in files["LICENSE"], "Include the MIT license")
    check(len(re.sub(r"```.*?```", "", files["README.md"].decode(), flags=re.S).split()) >= 40,
          "Claude needs a listing README")
    head, sep, body = files[SKILL].decode().partition("\n---\n")
    prefix = "---\nname: plan-feature\ndescription: >-\n  "
    check(head.startswith(prefix) and line(head[len(prefix):], 1024) and sep and body.strip(),
          "Check skill front matter and body")
    return files


def openai_manifest(meta, ui):
    """Map the Claude listing to Codex's compatibility format with no app dependency."""
    check(set(meta) == set(BASIC) | {"displayName", "documentationUrl", "privacyPolicyUrl",
                                    "supportUrl", "icon"}, "Unexpected Claude components")
    check(set(ui) == {"shortDescription", "longDescription", "defaultPrompt", "category",
                      "capabilities", "brandColor", "brandColorDark"}, "Check OpenAI fields")
    check(meta["name"] == NAME and meta["version"] == VERSION and meta["license"] == "MIT"
          and meta["icon"] == "./"+ICON and meta["repository"] == REPO, "Check planner identity")
    check(meta["author"] == {"name": "Kingsframe", "url": "https://github.com/kingsframe"}
          and meta["homepage"] == REPO+"/tree/main/planner/plugin", "Check publisher")
    for key, filename in (("documentationUrl", "README.md"), ("privacyPolicyUrl", "PRIVACY.md"),
                          ("supportUrl", "SUPPORT.md")):
        check(meta[key] == f"{REPO}/blob/main/planner/plugin/{filename}", f"Check {key}")
    check(line(meta["displayName"], 30) and line(meta["description"], 1024)
          and line(ui["shortDescription"], 30) and line(ui["longDescription"], 4000)
          and ui["category"] == "Developer Tools", "Check listing text")
    for items, count, size in ((meta["keywords"], 25, 120), (ui["capabilities"], 20, 120),
                               (ui["defaultPrompt"], 3, 128)):
        check(isinstance(items, list) and 0 < len(items) <= count
              and all(line(s, size) for s in items), "Check terms, capabilities and prompts")
    prompts = ui["defaultPrompt"]
    normalized = {" ".join(unicodedata.normalize("NFKC", p).casefold().split()) for p in prompts}
    check(len(normalized) == len(prompts) and all("@" not in p for p in prompts), "Check prompts")
    check(contrast(ui["brandColor"], "#ffffff") >= 2
          and contrast(ui["brandColorDark"], "#212121") >= 2, "Insufficient brand contrast")
    listing = dict(ui, displayName=meta["displayName"], developerName=meta["author"]["name"],
                   websiteURL=meta["homepage"], supportURL=meta["supportUrl"],
                   privacyPolicyURL=meta["privacyPolicyUrl"], composerIcon=meta["icon"],
                   logo=meta["icon"])
    return {**{k: meta[k] for k in BASIC}, "skills": "./skills/", "interface": listing}


def archive(payload):
    data = BytesIO()
    with ZipFile(data, "w") as z:
        for name, content in payload.items():
            info = ZipInfo(name, (2026, 12, 29, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, content, compress_type=ZIP_DEFLATED)
    with ZipFile(data) as z:
        check(z.testzip() is None and z.namelist() == list(payload)
              and all(z.read(n) == data for n, data in payload.items()), "ZIP readback failed")
    return data.getvalue()


def build(root=ROOT):
    files = sources(root)
    claude = files.pop(CLAUDE)
    ui = json.loads((root / "openai.json").read_bytes())
    openai = openai_manifest(json.loads(claude), ui)
    encoded = (json.dumps(openai, indent=2, ensure_ascii=False)+"\n").encode()
    packages = {"openai": archive({OPENAI: encoded, **files}),
                "claude": archive({CLAUDE: claude, **files})}
    out = root / "dist"
    check(not out.is_symlink(), "Expected a local dist folder")
    out.mkdir(exist_ok=True)
    sums = []
    paths = {}
    for platform, data in packages.items():
        paths[platform] = out / f"{NAME}-{platform}-{VERSION}.zip"
        sums.append(f"{sha256(data).hexdigest()}  {paths[platform].name}\n")
    for path in [*paths.values(), out / "SHA256SUMS"]:
        check(not path.is_symlink(), f"Refusing to write through a link: {path}")
    for platform, path in paths.items():
        path.write_bytes(packages[platform])
    (out / "SHA256SUMS").write_text("".join(sums), encoding="ascii")
    return paths


def local_marketplace(path, packages):
    """Stage the freshly built ZIPs for local CLI installation, outside both packages."""
    path.mkdir(parents=True, exist_ok=False)
    for host, package in packages.items():
        with ZipFile(package) as z:
            z.extractall(path / host)
    codex = {"name": "slate-planner-local", "interface": {"displayName": "Slate Planner Local"},
             "plugins": [{"name": NAME, "source": {"source": "local", "path": "./openai"},
                          "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                          "category": "Developer Tools"}]}
    claude = {"name": "slate-planner-local", "owner": {"name": "Kingsframe"},
              "plugins": [{"name": NAME, "source": "./claude"}]}
    for folder, data in ((".agents/plugins", codex), (".claude-plugin", claude)):
        entry = path / folder / "marketplace.json"
        entry.parent.mkdir(parents=True)
        entry.write_text(json.dumps(data, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--local", type=Path, help="also prepare a new local plugin catalog folder")
    args = parser.parse_args()
    if args.local and args.local.exists():
        parser.error("--local requires a new folder")
    paths = build()
    if args.local:
        local_marketplace(args.local, paths)
    print((ROOT / "dist/SHA256SUMS").read_text(), end="")

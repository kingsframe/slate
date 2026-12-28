"""Build the personal plugin and a Project-only text alternative. No network."""
from io import BytesIO
import json
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parent
VERSION = "0.6.0"
FILES = (".codex-plugin/plugin.json", ".app.json", "skills/slate/SKILL.md", "assets/slate.svg")
GITHUB_APP = "connector_76869538009648d5b282a4bb21c3d157"


def prepare(source):
    """Package only reviewed files. Keep local tests, notes and configuration out."""
    payload = {}
    for name in FILES:
        path = source / name
        if path.resolve() != source.resolve() / name or not path.is_file():
            raise ValueError(f"Expected a regular bundled file at {name}")
        payload[name] = path.read_bytes()
    plugin = json.loads(payload[FILES[0]])
    if (plugin["name"] != "slate-web" or plugin["apps"] != "./.app.json" or
            plugin["skills"] != "./skills/" or
            plugin["version"] != VERSION):
        raise ValueError("Check the plugin name, version and component paths")
    if json.loads(payload[FILES[1]]) != {"apps": {"github": {"id": GITHUB_APP, "required": True}}}:
        raise ValueError("The GitHub dependency changed")
    ui = plugin["interface"]
    labels = ui.get("capabilities")
    if not isinstance(labels, list) or len(labels) > 20 or any(
            not isinstance(label, str) or not label.strip() or len(label) > 120
            or label.splitlines() != [label] for label in labels):
        raise ValueError("Check interface.capabilities and its single-line labels")
    for prop in ("displayName", "shortDescription"):
        if not (0 < len(ui[prop]) <= 30):
            raise ValueError(f"Check {prop}")
    prompts = ui["defaultPrompt"]
    if len(set(prompts)) != len(prompts) or len(prompts) > 3 or any(
            not 0 < len(p) <= 128 or "\n" in p or "@" in p for p in prompts):
        raise ValueError("Check the starter prompts")
    if ui["logo"] != "./" + FILES[3] or ui["composerIcon"] != ui["logo"]:
        raise ValueError("Missing bundled icon")
    svg = ElementTree.fromstring(payload[FILES[3]])
    if svg.attrib["width"] != svg.attrib["height"] or not svg.attrib["width"].isdigit():
        raise ValueError("Expected a square icon")
    skill = payload[FILES[2]].decode("utf-8")
    prefix, header, body = skill.split("---\n", 2)
    if prefix or "name: slate" not in header.splitlines() or not body.strip():
        raise ValueError("Invalid Slate skill")
    project = (
        "Repository for this Project only = REPLACE_OWNER/REPLACE_REPO\n"
        "If unset or still a placeholder, ask for the repository before GitHub access. "
        "Use the following workflow for Slate requests.\n\n" + body.lstrip()
    )
    if len(project) > 7600:
        raise ValueError("Leave room for the repository name and Project context")
    return plugin, payload, project


def build(source=ROOT / "plugin", output=ROOT / "dist"):
    plugin, payload, project = prepare(source)
    buf = BytesIO()
    with ZipFile(buf, "w") as archive:
        for name, contents in payload.items():
            info = ZipInfo(name, date_time=(2026, 12, 28, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, contents, compress_type=ZIP_DEFLATED)
    with ZipFile(buf) as archive:
        if archive.testzip() or archive.namelist() != list(FILES) or any(
                archive.read(k) != v for k, v in payload.items()):
            raise ValueError("ZIP failed readback")
    output.mkdir(parents=True, exist_ok=True)
    zipped = output / f"{plugin['name']}-{plugin['version']}.zip"
    text = output / "Project-instructions.txt"
    zipped.write_bytes(buf.getvalue())
    text.write_text(project, encoding="utf-8")
    return zipped, text


if __name__ == "__main__":
    for path in build():
        print(path)

"""Local museum fixture. The host binds each view to its own test account."""
import json
import os
from pathlib import Path

FILE = Path(os.environ.get("TOUR_FILE", "tours.json"))


class Guide:
    def latest(self):
        return json.loads(FILE.read_text())["published"]


class Editor:
    def publish(self, title):
        data = json.loads(FILE.read_text())
        data["published"] = title
        FILE.write_text(json.dumps(data))


guide = Guide()
editor = Editor()

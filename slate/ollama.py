"""Optional single inference call to a local Ollama server, without agent tools."""
import json
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

from .core import FIELDS, prompt


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def draft(project, model):
    schema = {"type": "object", "additionalProperties": False, "required": list(FIELDS),
              "properties": {k: {"type": "string", "maxLength": 500} for k in FIELDS}}
    body = {"model": model, "prompt": prompt(project), "stream": False, "format": schema}
    request = Request("http://127.0.0.1:11434/api/generate", data=json.dumps(body).encode(),
                      headers={"Content-Type": "application/json"})
    with build_opener(ProxyHandler({}), NoRedirect).open(request, timeout=180) as response:
        return json.loads(json.load(response)["response"])

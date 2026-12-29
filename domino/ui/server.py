"""Serve the local UI and run the same analysis pipeline as the notebook."""

import json
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from openai import AuthenticationError, RateLimitError

from domino import build_chains, detect_mode, get_event, get_cause_effect
from domino.interface import Events, llm
from domino.ui.examples import get_examples

DIST = Path(__file__).resolve().parent / "dist"
PORT = 8765


def analyze(text, investor_profile=None):
    if detect_mode(text) == "validation":
        event, effect = get_cause_effect(text).events
    else:
        event, effect = get_event(text), None

    results = build_chains(event, effect, investor_profile=investor_profile)
    regimes = []
    for regime, paths in results.items():
        regimes.append({
            **regime.model_dump(),
            "rejected": "Not plausible" in paths,
            "paths": [path.model_dump()["events"] for path in paths if isinstance(path, Events)],
        })
    return {
        "event": event.model_dump(),
        "hypothesis": effect.model_dump() if effect else None,
        "regimes": regimes,
    }


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(DIST), **kwargs)

    def reply(self, status, data):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path not in ("/api/analyze", "/api/examples"):
            return self.reply(404, {"error": "Unknown endpoint."})
        host = self.headers.get("Host")
        port = self.server.server_port
        if host not in (f"localhost:{port}", f"127.0.0.1:{port}") or self.headers.get("Origin") != f"http://{host}":
            return self.reply(403, {"error": "Open Domino from the local server."})

        if self.path == "/api/examples":
            if llm.CLIENT is None:
                return self.reply(200, [])
            try:
                examples = get_examples()
            except Exception as exc:
                self.log_error("Examples unavailable: %s", type(exc).__name__)
                examples = []
            return self.reply(200, examples)

        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 < size <= 16000 or self.headers.get_content_type() != "application/json":
                raise ValueError
            data = json.loads(self.rfile.read(size))
            text = data["text"].strip()
            if not 1 <= len(text) <= 2000:
                raise ValueError
        except (KeyError, ValueError, TypeError, AttributeError):
            return self.reply(400, {"error": "Enter an event or hypothesis of up to 2,000 characters."})

        profile = data.get("investor_profile", llm.INVESTOR_PROFILE)
        if not isinstance(profile, str) or not 1 <= len(profile.strip()) <= 2000:
            return self.reply(400, {"error": "Enter an investor profile of up to 2,000 characters."})

        if llm.CLIENT is None:
            return self.reply(503, {"error": "Set OPENAI_API_KEY in the repository .env and restart Domino."})
        try:
            result = analyze(text, profile.strip())
        except AuthenticationError:
            return self.reply(502, {"error": "Check OPENAI_API_KEY in the repository .env and restart Domino."})
        except RateLimitError:
            return self.reply(429, {"error": "API limit reached. Check your quota or try again later."})
        except Exception as exc:
            self.log_error("Analysis failed: %s", type(exc).__name__)
            return self.reply(502, {"error": "Analysis could not finish. Check the local server log before retrying."})
        self.reply(200, result)


def main():
    if not (DIST / "index.html").is_file():
        raise SystemExit("Build the UI first with npm --prefix domino/ui run build")
    with ThreadingHTTPServer(("127.0.0.1", PORT), Handler) as server:
        print(f"Domino is running at http://127.0.0.1:{PORT}", flush=True)
        server.serve_forever()

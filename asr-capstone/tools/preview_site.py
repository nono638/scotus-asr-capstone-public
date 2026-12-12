"""The built public site (public/) on this laptop, to look at before it is published.

Accounts are in the site's pretend mode (the Firebase settings are left out), so nothing done
here reaches the real database. Nothing is published.

    python tools/preview_site.py        # opens http://127.0.0.1:8794/
"""

from __future__ import annotations

import argparse
import mimetypes
import re
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

PUBLIC = Path(__file__).resolve().parent.parent / "public"
CONFIG = b'window.SITE_CONFIG = { firebase: { apiKey: "" }, contactEmail: "" };\n'


class Handler(BaseHTTPRequestHandler):
    def reply(self, body: bytes, kind: str, code: int = 200) -> None:
        part = re.fullmatch(r"bytes=(\d+)-(\d*)", self.headers.get("Range", "")) if code == 200 else None
        if part and int(part[1]) < len(body):
            first, last = int(part[1]), min(int(part[2] or len(body) - 1), len(body) - 1)
            self.send_response(206)
            self.send_header("Content-Range", f"bytes {first}-{last}/{len(body)}")
            body = body[first:last + 1]
        else:
            self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        name = unquote(urlparse(self.path).path).lstrip("/")
        if name == "config.js":
            return self.reply(CONFIG, "text/javascript")
        path = (PUBLIC / name).resolve()
        if path.is_dir():
            path = path / "index.html"
        if not path.exists() and path.with_suffix(".html").exists():   # as Cloudflare serves them
            path = path.with_suffix(".html")
        if not path.is_relative_to(PUBLIC) or not path.exists():
            return self.reply(b"not found", "text/plain", 404)
        kind = "text/javascript" if path.suffix == ".js" else mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        body = path.read_bytes()
        if path.suffix == ".css":      # the pretend accounts' own strip would only confuse
            body += b" #test-banner { display: none !important; }"
        self.reply(body, kind + ("; charset=utf-8" if kind.startswith("text/") else ""))

    def handle(self):
        try:
            super().handle()
        except ConnectionError:      # the browser dropped a clip part-way
            pass

    def log_message(self, *args):
        pass


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--port", type=int, default=8794)
    p.add_argument("--no-browser", action="store_true")
    a = p.parse_args()
    server = ThreadingHTTPServer(("127.0.0.1", a.port), Handler)
    url = f"http://127.0.0.1:{a.port}/"
    print(f"Open {url}   (Ctrl+C ends it)", flush=True)
    if not a.no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Local preview of the website, served like GitHub Pages: /dir/ -> dir/index.html, unknown paths -> 404.html with
status 404. Nothing here is published (dot directory).

    python .github/scripts/preview.py [--port 8766]
"""

from __future__ import annotations

import argparse
import http.server
from functools import partial
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]   # --root serves a copy made by build_site.py --out


class Handler(http.server.SimpleHTTPRequestHandler):

    def _target(self) -> Path | None:
        path = Path(self.translate_path(self.path))
        if path.is_dir():
            path = path / "index.html"
        if not path.is_file() or ROOT not in path.resolve().parents or any(p.startswith(".") for p in path.relative_to(ROOT).parts):
            return None
        return path

    def do_GET(self):
        if self.path.split("?")[0].endswith("/") is False and Path(self.translate_path(self.path)).is_dir():
            self.send_response(301)
            self.send_header("Location", self.path.split("?")[0] + "/")
            self.end_headers()
            return
        target, status = self._target(), 200
        if target is None:
            target, status = ROOT / "404.html", 404
        body = target.read_bytes()
        self.send_response(status)
        self.send_header("Content-Type", self.guess_type(str(target)))
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):  # quiet
        pass


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8766)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    globals()["ROOT"] = args.root.resolve()
    server = http.server.ThreadingHTTPServer(("127.0.0.1", args.port), partial(Handler, directory=str(ROOT)))
    print(f"website preview: http://127.0.0.1:{args.port}/")
    server.serve_forever()


if __name__ == "__main__":
    main()

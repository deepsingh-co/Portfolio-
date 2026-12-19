#!/usr/bin/env python3
"""Local static server for the portfolio mirror.

Behaves like the live host where it matters:
  * /home, /work, /my-story are rewritten to the single-page index (deep-linkable)
  * /web-developer (no slash) redirects to /web-developer/ and serves index.html
  * correct MIME types for .mjs / .webp / .woff2 / .glb on every OS

Usage:  python serve.py [port]     (default 4173)
"""
import http.server
import os
import pathlib
import posixpath
import socketserver
import sys
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 4173

SPA_ROUTES = {"home", "work", "my-story"}


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        ".html": "text/html; charset=utf-8",
        ".js": "text/javascript; charset=utf-8",
        ".mjs": "text/javascript; charset=utf-8",
        ".css": "text/css; charset=utf-8",
        ".json": "application/json; charset=utf-8",
        ".webp": "image/webp",
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".svg": "image/svg+xml",
        ".ico": "image/x-icon",
        ".woff2": "font/woff2",
        ".woff": "font/woff",
        ".mp4": "video/mp4",
        ".webm": "video/webm",
        ".glb": "model/gltf-binary",
        ".wasm": "application/wasm",
        ".txt": "text/plain; charset=utf-8",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def log_message(self, fmt, *args):  # quieter console, still shows errors
        if args and str(args[0]).startswith(("4", "5")):
            sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))

    def do_GET(self):
        parsed = urllib.parse.urlsplit(self.path)
        raw_path = urllib.parse.unquote(parsed.path)
        path = posixpath.normpath(raw_path)
        first = path.lstrip("/").split("/", 1)[0]
        # Netlify-style clean routes -> the single-page home (always without a trailing slash,
        # so the page's relative asset paths keep resolving against the site root)
        if first in SPA_ROUTES:
            if raw_path.endswith("/"):
                self.send_response(301)
                self.send_header("Location", "/" + first)
                self.end_headers()
                return
            if path == "/" + first:
                self.path = "/index.html"
        super().do_GET()

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        self.send_header("Access-Control-Allow-Origin", "*")
        super().end_headers()


class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


if __name__ == "__main__":
    os.chdir(ROOT)
    with Server(("127.0.0.1", PORT), Handler) as httpd:
        print(f"Serving {ROOT} at http://127.0.0.1:{PORT}/  (Ctrl+C to stop)")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass

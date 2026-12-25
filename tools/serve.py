"""Shared by the scripts here: serves the repo on a free port and opens a headless Chromium on it."""

import functools, http.server, os, threading

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
FLAGS = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]


class Quiet(http.server.SimpleHTTPRequestHandler):
    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        ".js": "text/javascript",
        ".glb": "model/gltf-binary",
    }

    def log_message(self, *a):
        pass


def serve(root=ROOT):
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=root))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{s.server_port}"


def launch(p, args=()):
    """Playwright's own Chromium, or else the Chrome that is already on this computer"""
    for kw in ({}, {"channel": "chrome"}):
        try:
            return p.chromium.launch(args=FLAGS + list(args), **kw)
        except Exception as e:
            if "Executable doesn't exist" not in str(e) and "is not found" not in str(e):
                raise
    raise SystemExit("No browser to draw with. Run this once: playwright install chromium")


def page(p, url, width=900, height=900, scale=1):
    b = launch(p)
    pg = b.new_page(viewport={"width": width, "height": height}, device_scale_factor=scale)
    pg.on("pageerror", lambda e: print("page error:", e))
    pg.on("console", lambda m: print("page:", m.text[:400]) if m.type == "error" and "fonts" not in m.text else None)
    pg.route("**/fonts.g*/**", lambda r: r.abort())
    pg.goto(url)
    return b, pg

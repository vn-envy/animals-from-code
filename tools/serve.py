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


def page(p, url, width=900, height=900, scale=1):
    b = p.chromium.launch(args=FLAGS)
    pg = b.new_page(viewport={"width": width, "height": height}, device_scale_factor=scale)
    pg.on("pageerror", lambda e: print("page error:", e))
    pg.on("console", lambda m: print("page:", m.text[:400]) if m.type == "error" and "fonts" not in m.text else None)
    pg.route("**/fonts.g*/**", lambda r: r.abort())
    pg.goto(url)
    return b, pg

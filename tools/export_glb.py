"""Saves animals as standard .glb files for Blender, Unity, Godot, Unreal or any glTF viewer.

    python3 tools/export_glb.py fox tiger     only these, into glb/
    python3 tools/export_glb.py all

Each file has the painted mesh, its skeleton, eyes that move, and three clips: idle, walk (or swim), signature.
The fur shader can't travel in a glTF file, so the coat is a painted surface there.
"""

import argparse, base64, glob, os
from playwright.sync_api import sync_playwright
from serve import ROOT, page, serve


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("names", nargs="+")
    p.add_argument("--like", help="for a new animal: whose movement to borrow")
    p.add_argument("--out", default=os.path.join(ROOT, "glb"))
    a = p.parse_args()
    every = sorted(os.path.basename(f)[:-4] for f in glob.glob(os.path.join(ROOT, "library", "animals", "*.txt")))
    names = every if a.names == ["all"] else a.names
    os.makedirs(a.out, exist_ok=True)
    with sync_playwright() as pw:
        b, pg = page(pw, serve() + "/tools/export.html")
        pg.wait_for_function("window.ready")
        for n in names:
            r = pg.evaluate("([k, l]) => make(k, l || k)", [n, a.like])
            data = base64.b64decode(r["b64"])
            open(os.path.join(a.out, n + ".glb"), "wb").write(data)
            print(f"{n:12} {len(data)/1e6:5.2f} MB  {int(r['tris'])} triangles  {r['bones']} bones  {r['clips']}", flush=True)
        b.close()


if __name__ == "__main__":
    main()

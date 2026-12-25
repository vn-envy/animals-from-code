"""Saves a contact sheet of an animal, so you can see what a change did.

python3 tools/preview.py fox                 eight views: around, above, the face, the open mouth
python3 tools/preview.py fox --move pounce   the move, eight moments of it
python3 tools/preview.py fox --move trick    the signature move
python3 tools/preview.py wolf --like fox     a new animal, moving like the fox
"""

import argparse, base64, os
import cv2, numpy as np
from playwright.sync_api import sync_playwright
from serve import ROOT, page, serve


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("name")
    p.add_argument("--move")
    p.add_argument("--like", help="for a new animal: whose movement to borrow")
    p.add_argument("--seconds", type=float, default=4.0, help="how much of the move to show")
    p.add_argument("--size", type=int, default=520)
    p.add_argument("--out", default=os.path.join(ROOT, "preview"))
    a = p.parse_args()
    os.makedirs(a.out, exist_ok=True)
    with sync_playwright() as pw:
        b, pg = page(pw, serve() + "/tools/view.html?auto", a.size, a.size)
        pg.wait_for_function("window.ready")
        pg.evaluate("([k, l]) => show(k, l)", [a.name, a.like])
        pg.evaluate("run(1)")
        shots = []

        def snap(js):
            pg.evaluate(js)
            d = pg.evaluate("document.getElementById('c').toDataURL('image/jpeg', .9)")
            shots.append(cv2.imdecode(np.frombuffer(base64.b64decode(d.split(",")[1]), np.uint8), 1))

        if a.move:
            pg.evaluate("from(35, 8, 1.6)")
            pg.evaluate("m => m === 'trick' ? void one.trick() : void one.act(m)", a.move)
            for i in range(8):
                pg.evaluate(f"run({a.seconds/8})")
                snap("from(35, 8, 1.6)")
        else:
            for js in ("from(35)", "from(90)", "from(0)", "from(180)", "from(35, 60)", "face(30)", "face(90)", "face(20, true)"):
                snap(js)
        b.close()
    f = os.path.join(a.out, a.name + (f"-{a.move}" if a.move else "") + ".jpg")
    cv2.imwrite(f, np.vstack([np.hstack(shots[:4]), np.hstack(shots[4:])]), [cv2.IMWRITE_JPEG_QUALITY, 88])
    print(os.path.relpath(f))


if __name__ == "__main__":
    main()

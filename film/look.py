"""Stills from the film: python3 film/look.py tiger 6,9.2,12 [out.jpg] [step]   (steps through the scene so movement is right)"""

import base64, os, sys, time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import cv2, numpy as np
from playwright.sync_api import sync_playwright
from serve import page, serve

START = dict(hook=0, tiger=4, grid_farm=32, grid_wild=36.5, grid_rare=41, grid_sea=45.5, herd=50, end=77.5)
name, times = sys.argv[1], [float(q) for q in sys.argv[2].split(",")]
out = sys.argv[3] if len(sys.argv) > 3 else "/tmp/look.jpg"
full = len(times) == 1
with sync_playwright() as p:
    b, pg = page(p, serve() + "/film/film.html", 1920, 1080)
    pg.wait_for_function("window.ready", timeout=60000)
    t0 = time.time()
    pg.evaluate("n => open_(n)", name)
    print("opened", round(time.time() - t0, 1), "s")
    ims, t = [], START[name]
    for q in times:
        while t < q - 1e-6:  # coarse steps in between
            t = min(q, t + 1 / 10)
            if t < q - 1e-6:
                pg.evaluate("t => void draw(t, 0)", t)
        t0 = time.time()
        d = pg.evaluate("t => draw(t)", q)
        print(q, round(time.time() - t0, 2), "s")
        im = cv2.imdecode(np.frombuffer(base64.b64decode(d), np.uint8), 1)
        ims.append(im if full else cv2.resize(im, (960, 540), interpolation=cv2.INTER_AREA))
    b.close()
if len(ims) % 2 and len(ims) > 1:
    ims.append(np.zeros_like(ims[0]))
cv2.imwrite(out, ims[0] if full else np.vstack([np.hstack(ims[i : i + 2]) for i in range(0, len(ims), 2)]), [1, 90])

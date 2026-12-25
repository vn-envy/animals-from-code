"""Takes the round pictures for the page's picker, on the page itself, in each animal's own place.

python3 tools/faces.py fox tiger
python3 tools/faces.py all
"""

import argparse, base64, os
import cv2, numpy as np
from playwright.sync_api import sync_playwright
from serve import ROOT, page, serve

# half the height of the picture in units, and how far to the side the camera stands, in degrees
VIEW = dict(
    cow=(0.30, 8), horse=(0.30, 14), sheep=(0.27, 6), pig=(0.30, 4), rabbit=(0.30, 26), dog=(0.27, 0), cat=(0.22, 0),
    elephant=(0.50, -6), lion=(0.34, 0), tiger=(0.26, 4), giraffe=(0.26, 8), zebra=(0.29, 10), panda=(0.30, 0), fox=(0.25, 0),
    redpanda=(0.30, 4), snowleopard=(0.25, 2), pangolin=(0.36, 6), okapi=(0.29, 10), rhino=(0.34, 16), gharial=(0.50, -4),
    shoebill=(0.26, 14), axolotl=(0.42, 0), dolphin=(0.48, 0), orca=(0.60, 0), humpback=(0.62, 0), whaleshark=(0.62, -8),
    turtle=(0.60, 0), octopus=(0.46, 0), manta=(0.72, 0), clownfish=(0.46, 22), penguin=(0.27, 22),
)  # fmt: skip
BODY = {"dolphin", "orca", "humpback", "whaleshark", "turtle", "manta", "clownfish", "axolotl", "gharial"}  # not just the face
FIRST = "window.__manual = (a) => { window.app = a; }; window.run = (s) => { for (let i = 0; i < Math.round(s * 60); i++) app.tick(1 / 60); };"
SHOT = """async ([k, h, yaw, body]) => {
  if (k !== app.kind) await app.choose(k);
  const A = app.actor; A.S = { ...A.S, idles: ['glance'] }; run(5.2); A.idleAt = 99; A.twitch = () => {};
  for (let i = 0; i < 70; i++) { A.acts = []; A.idleAt = 99; A.sitTo = 0; app.tick(1 / 60); }
  if (app.snack) app.snack.o.visible = false;
  const V3 = app.camera.position.constructor, v = new V3(), eyes = A.cr.eyes, at = (n) => A.b[n].getWorldPosition(new V3());
  if (body) v.copy(at('chest')).lerp(at('head'), k === 'axolotl' || k === 'gharial' ? 1 : 0.35);
  else if (k === 'octopus') { v.copy(at('head')); v.y += 0.12; }
  else if (k === 'pangolin') { v.copy(at('head')).lerp(at('chest'), 0.35); v.y += 0.03; }
  else { for (const e of eyes) v.add(e.holder.getWorldPosition(new V3())); v.multiplyScalar(1 / eyes.length).lerp(app.mouthAt(new V3()), 0.18); v.y += h * 0.14; }
  const cam = app.camera, d = h / Math.tan((10 * Math.PI) / 180), y = (yaw * Math.PI) / 180;
  cam.fov = 20; cam.aspect = 1; cam.updateProjectionMatrix(); cam.position.set(v.x + Math.sin(y) * d, v.y + 0.06 * d, v.z + Math.cos(y) * d); cam.rotation.order = 'XYZ'; cam.lookAt(v);
  if (app.world.water) app.world.water.wNear.value = d - 0.3;
  app.bits.points.visible = false; app.renderer.setPixelRatio(2); app.renderer.setSize(320, 320, false); app.renderer.render(app.scene, cam);
  const png = document.getElementById('stage').toDataURL('image/png'); app.bits.points.visible = true; cam.fov = 34; app.frame(); return png;
}"""


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("names", nargs="+")
    p.add_argument("--out", default=os.path.join(ROOT, "library", "faces"))
    a = p.parse_args()
    os.makedirs(a.out, exist_ok=True)
    with sync_playwright() as pw:
        b, pg = page(pw, "about:blank", 320, 320)
        pg.add_init_script(FIRST)
        pg.goto(serve() + "/library/index.html")
        pg.wait_for_function("!document.getElementById('go').disabled", timeout=90000)
        pg.evaluate("document.getElementById('go').click()")
        for n in VIEW if a.names == ["all"] else a.names:
            h, yaw = VIEW.get(n, (0.28, 6))
            d = pg.evaluate(SHOT, [n, h, yaw, n in BODY])
            im = cv2.imdecode(np.frombuffer(base64.b64decode(d.split(",")[1]), np.uint8), 1)
            cv2.imwrite(
                os.path.join(a.out, n + ".jpg"),
                cv2.resize(im, (192, 192), interpolation=cv2.INTER_AREA),
                [cv2.IMWRITE_JPEG_QUALITY, 84],
            )
            print(n, flush=True)
        b.close()


if __name__ == "__main__":
    main()

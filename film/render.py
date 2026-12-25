"""Renders the launch film, one file per scene. film/join.py puts them together.

python3 film/stages.py                 once, for the data
python3 film/render.py hook tiger      these scenes, into film/out/
python3 film/render.py play            the interactions, filmed on the real page
python3 film/render.py --stills play 1.2     one frame of each clip, to look at
"""

import base64, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
from playwright.sync_api import sync_playwright
from serve import FLAGS, page, serve

FPS, OUT = 30, os.path.join(HERE, "out")
# start and end on the film's clock, in seconds
SCENES = dict(
    hook=(0, 4),
    tiger=(4, 32),
    grid_farm=(32, 36.5),
    grid_wild=(36.5, 41),
    grid_rare=(41, 45.5),
    grid_sea=(45.5, 50),
    herd=(50, 55),
    end=(77.5, 84.5),
)
# animal, what the finger does, the words
CLIPS = [
    ("dog", "film.acts.tap('ffootR', .25, 0, -45)", "Dog", "Shakes hands"),
    ("cat", "film.acts.stroke('chest', 'pelvis', 60)", "Cat", "Purrs when stroked"),
    ("panda", "film.acts.feed", "Panda", "Drag it some bamboo"),
    ("elephant", "film.acts.star", "Elephant", "Takes a shower"),
    ("lion", "film.acts.star", "Lion", "Roars"),
    ("pangolin", "film.acts.star", "Pangolin", "Rolls into a ball"),
    ("octopus", "film.acts.star", "Octopus", "Changes colour"),
    ("dolphin", "film.acts.star", "Dolphin", "Loops the loop"),
    ("penguin", "film.acts.star", "Penguin", "Slides on its belly"),
]
# how far the camera steps back and up, for the tall ones
BACK = dict(dog=(0.35, 0.05), cat=(0.35, 0.06), panda=(0.75, 0.14), elephant=(1.7, 0.42), lion=(0.7, 0.14), dolphin=(0.6, 0.1))
CLIP = 2.5


def encoder(name):
    cmd = f"ffmpeg -y -loglevel error -f image2pipe -c:v mjpeg -framerate {FPS} -i - -vf".split()
    cmd += ["scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p"]
    cmd += "-c:v libx264 -preset medium -crf 17 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -video_track_timescale 30000".split()
    return subprocess.Popen(cmd + [os.path.join(OUT, name + ".part.mp4")], stdin=subprocess.PIPE)


def finish(p, name):
    p.stdin.close()
    if p.wait():
        raise SystemExit("ffmpeg failed on " + name)
    os.replace(os.path.join(OUT, name + ".part.mp4"), os.path.join(OUT, name + ".mp4"))


def scene(pw, name):
    b, pg = page(pw, serve() + "/film/film.html", 1920, 1080)
    pg.wait_for_function("window.ready", timeout=60000)
    pg.evaluate("n => open_(n)", name)
    a, z = SCENES[name]
    n, p, t0 = round((z - a) * FPS), encoder(name), time.time()
    for i in range(n):
        p.stdin.write(base64.b64decode(pg.evaluate("t => draw(t)", a + i / FPS)))
        if i % 60 == 59:
            print(f"{name} {i+1}/{n} {time.time()-t0:.0f}s", flush=True)
    finish(p, name)
    b.close()
    print(name, "done", round(time.time() - t0), "s", flush=True)


def clips(pw, only=None, still=None):
    b = pw.chromium.launch(args=FLAGS + ["--autoplay-policy=no-user-gesture-required"])
    pg = b.new_page(viewport={"width": 1920, "height": 1080})
    pg.on("pageerror", lambda e: print("page error:", e))
    pg.route("**/fonts.g*/**", lambda r: r.abort())
    pg.add_init_script(path=os.path.join(HERE, "play.js"))
    url = serve()
    pg.goto(url + "/library/index.html")
    pg.wait_for_function("!document.getElementById('go').disabled", timeout=90000)
    # keep the page's layout, lower its buttons so the animal can be large, and leave only the picture
    pg.add_style_tag(
        content=f"@font-face{{font-family:Bric;src:url({url}/film/fonts/bricolage-grotesque-latin-wght-normal.woff2);font-weight:200 800}} body>*:not(#stage){{opacity:0!important}} .bottom{{transform:translateY(44px)}}"
    )
    pg.evaluate("Promise.all([document.fonts.load('800 90px Bric'),document.fonts.load('500 30px Bric')])")
    pg.evaluate("document.getElementById('go').click()")
    pg.wait_for_timeout(500)
    shots = []
    for k, act, name, what in CLIPS:
        if only and k not in only:
            continue
        pg.evaluate("k => film.start(k)", k)
        pg.evaluate("b => void (film.back = b)", BACK.get(k))
        t0, n = time.time(), round(CLIP * FPS)
        js = f"q => film.frame({act.split('(')[0] if '(' not in act else 'window.__act'}, {name!r}, {what!r}, q)"
        if "(" in act:
            pg.evaluate(f"void (window.__act = {act})")
        if still:
            for i in range(round(max(still) * FPS) + 1):
                hit = any(round(s * FPS) == i for s in still)
                d = pg.evaluate(js, 0.9 if hit else 0)
                if hit:
                    shots.append(base64.b64decode(d))
        else:
            p = encoder("play_" + k)
            for i in range(n):
                p.stdin.write(base64.b64decode(pg.evaluate(js, 0.92)))
            finish(p, "play_" + k)
        print(k, round(time.time() - t0), "s", flush=True)
    b.close()
    return shots


def main():
    os.makedirs(OUT, exist_ok=True)
    a = sys.argv[1:]
    with sync_playwright() as pw:
        if a and a[0] == "--stills":
            import cv2, numpy as np

            who = a[1][5:].split(",") if a[1].startswith("play:") else None
            t = [float(q) for q in a[2].split(",")]
            s = [
                cv2.resize(cv2.imdecode(np.frombuffer(d, np.uint8), 1), (960, 540), interpolation=cv2.INTER_AREA)
                for d in clips(pw, who, t)
            ]
            w = len(t) if len(t) > 1 else 3
            s += [np.zeros_like(s[0])] * (-len(s) % w)
            cv2.imwrite("/tmp/play.jpg", np.vstack([np.hstack(s[i : i + w]) for i in range(0, len(s), w)]), [1, 88])
            return
        for n in a or [*SCENES, "play"]:
            if n.startswith("play"):
                clips(pw, n[5:].split(",") if ":" in n else None)
            else:
                scene(pw, n)


if __name__ == "__main__":
    main()

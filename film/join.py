"""Joins the rendered scenes and adds the soundtrack: python3 film/join.py   writes media/launch.mp4"""

import os, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
ORDER = ["hook", "tiger", "grid_farm", "grid_wild", "grid_rare", "grid_sea", "herd"]
ORDER += ["play_" + k for k in ("dog", "cat", "panda", "elephant", "lion", "pangolin", "octopus", "dolphin", "penguin")] + ["end"]

with open(os.path.join(OUT, "list.txt"), "w") as f:
    f.writelines(f"file '{n}.mp4'\n" for n in ORDER)
film = os.path.join(OUT, "film.mp4")
subprocess.run(
    f"ffmpeg -y -loglevel error -f concat -safe 0 -i {OUT}/list.txt -i {OUT}/sound.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart {film}".split(),
    check=True,
)
print(film, round(os.path.getsize(film) / 1e6, 1), "MB")

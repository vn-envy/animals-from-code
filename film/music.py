"""The film's soundtrack: a small tune made of plucks, bass and drums, and the animals' own voices on top.

python3 film/music.py      writes film/out/sound.wav
"""

import os, subprocess
import numpy as np, scipy.signal as sg
from scipy.io import wavfile

HERE = os.path.dirname(os.path.abspath(__file__))
SND = os.path.join(HERE, "..", "library", "snd")
SR, END, BEAT = 44100, 84.5, 0.5
rng = np.random.default_rng(4)
N = int(END * SR)
music, calls = np.zeros((N, 2)), np.zeros((N, 2))
hz = lambda m: 440 * 2 ** ((m - 69) / 12)


def put(bus, t, x, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N or i < 0:
        return
    x = x[: N - i]
    bus[i : i + len(x), 0] += x * gain * np.cos((pan + 1) * np.pi / 4)
    bus[i : i + len(x), 1] += x * gain * np.sin((pan + 1) * np.pi / 4)


def filt(x, f, kind, o=2):
    return sg.sosfilt(sg.butter(o, f, kind, fs=SR, output="sos"), x)


def pluck(m, d=0.7, bright=1.0):  # a wooden bar, struck
    t = np.arange(int(d * SR)) / SR
    f = hz(m)
    y = (
        np.sin(2 * np.pi * f * t) * np.exp(-t * 7)
        + 0.32 * bright * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 22)
        + 0.12 * bright * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 55)
    )
    y[: int(0.004 * SR)] += rng.normal(0, 0.10, int(0.004 * SR)) * np.linspace(1, 0, int(0.004 * SR))
    return y * np.minimum(1, t / 0.002)


def bass(m, d=0.45):
    t = np.arange(int(d * SR)) / SR
    f = hz(m)
    y = (
        np.sin(2 * np.pi * f * t)
        + 0.35 * np.sin(4 * np.pi * f * t) * np.exp(-t * 6)
        + 0.12 * np.sin(6 * np.pi * f * t) * np.exp(-t * 9)
    )
    return np.tanh(y * 1.2) * np.minimum(1, t / 0.006) * np.minimum(1, (d - t) / 0.06)


def kick():
    t = np.arange(int(0.28 * SR)) / SR
    return np.sin(2 * np.pi * (48 * t + 9 * (1 - np.exp(-t * 26)))) * np.exp(-t * 13) + 0.25 * filt(
        rng.normal(size=len(t)), 2500, "high"
    ) * np.exp(-t * 260)


def shaker(d=0.07):
    n = int(d * SR)
    return filt(rng.normal(size=n), 6500, "high") * np.hanning(n) ** 0.6


def clap():
    n = int(0.18 * SR)
    t = np.arange(n) / SR
    e = sum(np.exp(-np.clip(t - q, 0, None) * 90) * (t >= q) for q in (0, 0.011, 0.023)) + 1.2 * np.exp(
        -np.clip(t - 0.03, 0, None) * 24
    ) * (t >= 0.03)
    return filt(rng.normal(size=n), [900, 4200], "band") * e * 0.5


def pad(ms, d):
    n = int(d * SR)
    t = np.arange(n) / SR
    y = sum(sg.sawtooth(2 * np.pi * hz(m) * k * t + rng.uniform(0, 6)) for m in ms for k in (0.997, 1.003)) / len(ms)
    return filt(y, 900, "low", 3) * np.minimum(1, t / 0.5) * np.minimum(1, (d - t) / 0.5)


def whoosh(d, up=True):
    n = int(d * SR)
    u = np.linspace(0, 1, n)
    x, out = rng.normal(size=n), np.zeros(n)
    for k in range(24):  # a band that slides
        a, b = k * n // 24, (k + 1) * n // 24 + 1500
        f = 350 * 12 ** (k / 23 if up else 1 - k / 23)
        s = filt(x[a : min(b, n)], [f, min(f * 2.2, 18000)], "band")
        w = np.ones(len(s))
        w[: min(1500, len(s))] = np.linspace(0, 1, min(1500, len(s)))
        w[-min(1500, len(s)) :] *= np.linspace(1, 0, min(1500, len(s)))
        out[a : a + len(s)] += s * w
    return out * (u**2 if up else (1 - u) ** 2 * np.minimum(1, u * 30))


def load(name):
    r = subprocess.run(
        f"ffmpeg -loglevel error -i {os.path.join(SND, name)}.mp3 -ac 1 -ar {SR} -f f32le -".split(),
        capture_output=True,
        check=True,
    )
    return np.frombuffer(r.stdout, np.float32).astype(float)


# ---- the tune. D major, a new chord wherever the picture changes ----
CH = dict(
    D=(38, (62, 66, 69, 73)),
    Bm=(35, (59, 62, 66, 69)),
    G=(43, (59, 62, 67, 71)),
    A=(45, (61, 64, 69, 73)),
    Em=(40, (59, 64, 67, 71)),
    F=(42, (61, 66, 69, 73)),
)
# start, chord, how much is playing: 0 plucks only, 1 with bass, 2 with drums, 3 everything
SCORE = [
    (4, "D", 1),
    (6, "Bm", 1),
    (8, "G", 2),
    (11, "A", 2),
    (13, "D", 2),
    (14.5, "Bm", 2),
    (16, "G", 2),
    (17.5, "A", 2),
    (19, "Em", 1),
    (21, "G", 1),
    (22.5, "D", 1),
    (24, "A", 1),
    (25.5, "D", 3),
    (27, "G", 3),
    (28, "Bm", 1),
    (29.5, None, 0),
]
for a, cs in ((32, ("D", "G")), (36.5, ("Bm", "A")), (41, ("Em", "G")), (45.5, ("F", "A"))):
    SCORE += [(a, cs[0], 3), (a + 2.5, cs[1], 3)]
SCORE += (
    [(50, "D", 3), (52.5, "G", 3)]
    + [(55 + 2.5 * i, c, 3) for i, c in enumerate(("D", "Bm", "G", "A", "D", "Em", "G", "Bm", "A"))]
    + [(77.5, "D", 2), (79.5, "G", 2), (81.5, "D", 1), (83, None, 0)]
)
PAT = [0, 2, 1, 3, 2, 1, 3, 2, 0, 3, 1, 2]
for (a, c, lvl), b in zip(SCORE, [s[0] for s in SCORE[1:]] + [END]):
    if c is None:
        continue
    root, notes = CH[c]
    put(music, a, pad(notes, b - a + 0.5), 0.050)
    for i in range(round((b - a) / (BEAT / 2))):
        t = a + i * BEAT / 2
        n = notes[PAT[i % 12]] + (12 if i % 6 == 3 else 0)
        put(
            music,
            t + rng.normal(0, 0.003),
            pluck(n, bright=0.8 + 0.3 * (i % 4 == 0)),
            (0.25 if i % 2 == 0 else 0.17) * rng.uniform(0.88, 1.05),
            0.45 * np.sin(i * 1.7),
        )
        if lvl >= 1 and i % 2 == 0 and (i // 2) % 5 in (0, 1, 3):
            put(music, t, bass(root if (i // 2) % 5 != 3 else root + 7), 0.135)
        if lvl >= 2:
            if i % 2 == 0:
                put(music, t, kick(), 0.34)
            put(music, t, shaker(), 0.055 if i % 2 else 0.028, 0.3)
        if lvl >= 3 and i % 4 == 2:
            put(music, t, clap(), 0.15)
# the opening: two notes and keys being typed
put(music, 0.0, pad((50, 57, 62, 66), 4.4), 0.085)
for t, m in ((0.15, 74), (0.65, 69), (1.15, 66), (2.0, 78), (2.5, 74), (3.0, 81)):
    put(music, t, pluck(m, 1.4), 0.20, rng.uniform(-0.4, 0.4))
for i in range(9):
    n = int(0.018 * SR)
    put(
        music,
        1.50 + i * 0.062 + rng.normal(0, 0.008),
        filt(rng.normal(size=n), [1800, 7000], "band") * np.exp(-np.arange(n) / n * 5),
        0.16,
        rng.uniform(-0.3, 0.3),
    )
# after the roar: a held chord and a climb into the grids
put(music, 29.4, pad((47, 54, 59), 2.9), 0.075)
for i, m in enumerate((62, 66, 69, 74, 78, 81)):
    put(music, 31.0 + i * BEAT / 3, pluck(m, 0.6), 0.13 + 0.02 * i, 0.2 * (-1) ** i)
put(music, 31.2, whoosh(0.8), 0.10)
# things that happen on screen
for t in (3.5, 28.0):
    put(music, t, whoosh(0.7), 0.12)
for t in (11.05, 16.15):
    put(music, t, whoosh(1.6), 0.055)
put(music, 19.8, whoosh(1.4), 0.07)
for i in range(26):  # the shapes landing
    put(music, 4.4 + i * 0.105, pluck(62 + [0, 4, 7, 11, 12, 16, 19][i % 7] + 12 * (i > 13), 0.25), 0.055, rng.uniform(-0.6, 0.6))
for t in (32, 36.5, 41, 45.5, 50, 55, 77.5):
    put(music, t, whoosh(0.5, False), 0.09)
put(music, 83.0, pluck(62, 1.4), 0.2), put(music, 83.0, pluck(69, 1.4), 0.16), put(music, 83.02, pluck(78, 1.4), 0.16), put(
    music, 83.0, bass(38, 1.2), 0.22
)

# ---- the animals ----
VOICES = [("tiger1", 30.0, 1.9)]
VOICES += [("cow1", 34.6, 0.5), ("sheep1", 35.2, 0.34), ("dog1", 35.7, 0.4), ("cat1", 36.0, 0.3)]
VOICES += [("elephant1", 39.15, 0.34), ("lion1", 39.5, 0.4), ("zebra1", 40.2, 0.28)]
VOICES += [("redpanda1", 43.7, 0.34), ("gharial1", 44.1, 0.3), ("shoebill1", 44.5, 0.3)]
VOICES += [("dolphin3", 48.1, 0.3), ("humpback1", 47.9, 0.42), ("orca1", 48.9, 0.26), ("penguin2", 49.1, 0.24)]
VOICES += [
    ("sheep3", 50.6, 0.25),
    ("horse2", 51.4, 0.25),
    ("pig2", 52.2, 0.3),
    ("dog3", 53.0, 0.3),
    ("rabbit1", 53.5, 0.3),
    ("cat2", 53.9, 0.26),
]
P = lambda i: 55 + 2.5 * i
VOICES += [
    ("dog3", P(0) + 0.42, 0.7),
    ("purr", P(1) + 0.3, 0.9),
    ("munch", P(2) + 1.35, 0.7),
    ("crunch", P(2) + 1.75, 0.6),
    ("water", P(3) + 1.38, 0.75),
    ("lion1", P(4) + 0.62, 0.95),
    ("pangolin2", P(5) + 0.4, 0.7),
    ("thud", P(5) + 1.5, 0.5),
    ("octopus2", P(6) + 0.55, 0.8),
    ("bubbles", P(6) + 1.2, 0.45),
    ("dolphin3", P(7) + 0.48, 0.7),
    ("dolphin1", P(7) + 1.5, 0.55),
    ("whoosh", P(8) + 0.78, 0.7),
    ("penguin1", P(8) + 1.5, 0.5),
]
VOICES += [("redpanda2", 78.9, 0.6)]
until = {P(1) + 0.3: 2.2, P(4) + 0.62: 1.9, P(3) + 1.38: 1.15}
for name, t, g in VOICES:
    x = load(name)
    if t in until and len(x) > until[t] * SR:
        x = x[: int(until[t] * SR)].copy()
        x[-8000:] *= np.linspace(1, 0, 8000)
    put(calls, t, x, g, rng.uniform(-0.25, 0.25) if g < 0.5 else 0)

# music steps back a little for a voice
env = sg.sosfiltfilt(sg.butter(1, 3, "low", fs=SR, output="sos"), np.abs(calls).max(1))
duck = 1 / (1 + 3.2 * np.clip(env, 0, None))
ir = rng.normal(size=(int(1.1 * SR), 2)) * np.exp(-np.arange(int(1.1 * SR)) / SR * 5.5)[:, None]
ir = filt(ir.T, 5000, "low").T
wet = np.stack([sg.fftconvolve(music[:, k], ir[:, k])[:N] for k in (0, 1)], 1)
mix = (music + 0.010 * wet) * duck[:, None] + calls * 0.78
mix = filt(mix.T, 32, "high").T
mix[-int(0.7 * SR) :] *= np.linspace(1, 0, int(0.7 * SR))[:, None] ** 1.5
mix = np.tanh(mix / np.abs(mix).max() * 1.7) * 0.86
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
wavfile.write(os.path.join(HERE, "out", "raw.wav"), SR, (mix * 32767).astype(np.int16))
subprocess.run(
    f"ffmpeg -y -loglevel error -i {HERE}/out/raw.wav -af loudnorm=I=-15:TP=-1.5:LRA=9 -ar 48000 {HERE}/out/sound.wav".split(),
    check=True,
)
print("film/out/sound.wav")

"""Every call and small sound, made from a voice model. No recordings.

    python3 sculpt/voices.py             all of them, into library/snd/ (needs ffmpeg)
    python3 sculpt/voices.py lion fox    only these

voice() is the heart of it: harmonics shaped by the resonances of a throat, with the wobble, grit and breath that real voices have.
"""

import argparse, os, subprocess, zlib
import numpy as np, scipy.signal as sg

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "library", "snd")
SR = 32000
rng = np.random.default_rng(7)
N = rng.normal


def seed(name):
    """every voice has its own random stream, so it comes out the same whatever else is built"""
    rng.bit_generator.state = np.random.default_rng(zlib.crc32(name.encode())).bit_generator.state


def flt(x, a, b=None, t="bp", o=2):
    if t == "bp":
        return sg.sosfiltfilt(sg.butter(o, [a, b], "bp", fs=SR, output="sos"), x)
    return sg.sosfiltfilt(sg.butter(o, a, t, fs=SR, output="sos"), x)


lp = lambda x, f: flt(x, f, t="lp")
hp = lambda x, f: flt(x, f, t="hp")


def slow(n, f):
    x = lp(N(size=n + 4000), f)[2000 : 2000 + n]
    return x / (x.std() + 1e-9)


from scipy.interpolate import PchipInterpolator as PC


def cv(p, n):
    a = np.array(p, float)
    t = np.linspace(0, 1, n)
    return PC(a[:, 0], a[:, 1])(t) if len(a) > 2 else np.interp(t, a[:, 0], a[:, 1])


def fin(x, h=70, fi=0.006, fo=0.05, lvl=0.89):
    x = hp(x, h)
    n = int(fi * SR)
    m = int(fo * SR)
    x[:n] *= np.linspace(0, 1, n)
    x[-m:] *= np.linspace(1, 0, m) ** 1.5
    return x / np.abs(x).max() * lvl


made = []


def save(name, x):
    cmd = f"ffmpeg -y -loglevel error -f f32le -ar {SR} -ac 1 -i - -b:a 64k".split()
    subprocess.run(cmd + [os.path.join(OUT, name + ".mp3")], input=x.astype(np.float32).tobytes(), check=True)
    made.append((name, x))


def out(name, x, **k):
    save(name, fin(x, **k))


def room(x, d=0.3, g=0.16, dec=10, top=4200):
    """a little of the space around the animal"""
    n = int(d * SR)
    ir = N(size=n) * np.exp(-np.arange(n) / SR * dec)
    ir = lp(ir, top)
    ir /= np.sqrt((ir**2).sum())
    return np.r_[x, np.zeros(n)] + g * np.r_[sg.fftconvolve(x, ir)[: len(x) + n - 1], 0]


def body(f, F):  # vocal tract: resonances (frequency, width, gain)
    e = 0
    for fc, bw, g in F:
        e = e + g / (1 + ((f - fc) / (bw / 2)) ** 2)
    return e


def voice(
    dur,
    f0,
    F,
    amp,
    breath=0.1,
    rough=0,
    rrate=32,
    jit=0.012,
    shim=0.10,
    tilt=1.0,
    scale=None,
    sub=0,
    split=0,
    vib=(0, 0),
    top=9000,
):
    """harmonics shaped by a throat, with the wobble, grit and breath that real voices have"""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = cv(f0, n) * (1 + jit * slow(n, 28) + jit * 0.6 * slow(n, 6))
    f = f * (1 + vib[1] * np.sin(2 * np.pi * vib[0] * t + N() * 3))
    ph = np.cumsum(f) / SR * 2 * np.pi
    s = np.ones(n) if scale is None else cv(scale, n)
    y = np.zeros(n)
    r = cv(rough, n) if isinstance(rough, list) else np.full(n, float(rough))
    K = int(top / f.min())
    for k in range(1, min(K, 110) + 1):
        fk = f * k
        a = body(fk / s, F) * k**-tilt * (fk < SR * 0.46)
        if a.max() < 1e-4:
            continue
        d = N(size=1)[0] * 3.0
        y += a * np.sin(ph * k + d + r * 0.5 * slow(n, 90) * min(k, 8) * 0.35)
        if sub:
            y += sub * r * body(fk * 1.5 / s, F) * k**-tilt * np.sin(ph * (k + 0.5) + d)
        if split:
            y += 0.55 * a * np.sin(ph * k * (1 + split) + d * 2)
    m = 1 - r * (0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(rrate * (1 + 0.12 * slow(n, 9))) / SR)) ** 1.5
    m *= 1 + shim * slow(n, 40) * 0.5
    nz = N(size=n)
    Z = sg.stft(nz, SR, nperseg=512)[2]
    fr = np.linspace(0, SR / 2, 257)
    ts = np.interp(np.linspace(0, 1, Z.shape[1]), np.linspace(0, 1, n), s)
    E = np.stack([body(fr / q, F) for q in ts], 1) * np.clip(fr / 300, 0.1, 1)[:, None] ** 0.5
    nb = sg.istft(Z * E, SR, nperseg=512)[1][:n]
    nb = np.pad(nb, (0, n - len(nb)))
    y = y / (np.abs(y).max() + 1e-9) * m
    nb = nb / (np.abs(nb).max() + 1e-9)
    gate = 0.6 + 0.4 * np.sin(ph)
    b = cv(breath, n) if isinstance(breath, list) else breath
    return (y + b * nb * gate * m) * cv(amp, n)


def puff(dur, F, amp, am=None):
    n = int(dur * SR)
    y = voice(dur, [[0, 90], [1, 80]], F, [[0, 1], [1, 1]], breath=1)
    nz = N(size=n)
    Z = sg.stft(nz, SR, nperseg=512)[2]
    fr = np.linspace(0, SR / 2, 257)
    y = sg.istft(Z * body(fr, F)[:, None], SR, nperseg=512)[1][:n]
    y = np.pad(y, (0, n - len(y)))
    y = y / np.abs(y).max() * cv(amp, n)
    return y if am is None else y * am(np.arange(n) / SR)


def join(L, gap):
    y = []
    gap = gap if isinstance(gap, list) else [gap] * len(L)
    for x, g in zip(L, gap):
        y += [x, np.zeros(int(max(0, g) * SR))]
    return np.concatenate(y)


def at(n, L):
    y = np.zeros(int(n * SR))
    for t, x in L:
        k = int(t * SR)
        m = min(len(x), len(y) - k)
        if m > 0:
            y[k : k + m] += x[:m]
    return y


def bubble(f=600, d=0.09, up=1.8, a=1):
    n = int(d * SR)
    t = np.arange(n) / SR
    return a * np.sin(2 * np.pi * (f * t + f * (up - 1) / (2 * d) * t * t)) * np.exp(-t / d * 3.2) * np.minimum(1, t / 0.004)


def bubbles(dur, n, lo=350, hi=1500, env=None):
    return at(
        dur + 0.2,
        [
            (
                q := rng.uniform(0, 1) ** 0.8 * dur,
                bubble(
                    rng.uniform(lo, hi) ** 1.0,
                    rng.uniform(0.03, 0.12),
                    rng.uniform(1.3, 2.4),
                    rng.uniform(0.25, 1) * (1 if env is None else np.interp(q / dur, *env)),
                ),
            )
            for _ in range(n)
        ],
    )


def sea(x, d=1.4, g=0.5, top=2600):
    return room(x, d, g, 3.2, top)


V = {}


def snd(f):
    V[f.__name__] = f
    return f


@snd
def cow():
    F = [(500, 190, 1), (860, 240, 0.95), (1420, 380, 0.5), (2500, 700, 0.16), (3600, 700, 0.13), (4100, 800, 0.12)]
    y = voice(
        1.95,
        [[0, 112], [0.05, 168], [0.12, 152], [0.25, 170], [0.6, 179], [0.82, 170], [1, 132]],
        F,
        [[0, 0], [0.05, 0.5], [0.16, 0.85], [0.45, 1], [0.8, 0.85], [0.94, 0.5], [1, 0]],
        breath=[[0, 0.5], [0.12, 0.10], [0.8, 0.08], [1, 0.4]],
        rough=[[0, 0.7], [0.12, 0.25], [0.5, 0.12], [0.85, 0.3], [1, 0.5]],
        rrate=31,
        jit=0.007,
        tilt=0.95,
        sub=0.30,
        scale=[[0, 0.72], [0.18, 0.98], [0.6, 1.04], [1, 0.80]],
    )
    out("cow1", room(np.tanh(1.4 * y / np.abs(y).max()), 0.3, 0.12, 14), h=80, fo=0.1)
    y = voice(
        1.05,
        [[0, 120], [0.1, 165], [0.4, 176], [0.8, 166], [1, 138]],
        F,
        [[0, 0], [0.08, 0.7], [0.35, 1], [0.8, 0.7], [1, 0]],
        breath=[[0, 0.4], [0.2, 0.1], [1, 0.35]],
        rough=[[0, 0.5], [0.2, 0.2], [1, 0.4]],
        rrate=31,
        jit=0.008,
        tilt=0.95,
        sub=0.30,
        scale=[[0, 0.70], [0.3, 1.0], [1, 0.78]],
    )
    out("cow2", room(np.tanh(1.4 * y / np.abs(y).max()), 0.3, 0.12, 14), h=80, fo=0.1)


@snd
def dog():
    F = [(780, 260, 1), (1300, 330, 0.95), (1950, 420, 0.7), (3200, 900, 0.28), (4400, 1100, 0.16)]

    def woof(d, f, k=1.0, r=0.40, b=0.45):
        y = voice(
            d,
            [[0, f * 0.62], [0.18, f * 0.94], [0.42, f * 1.06], [0.68, f * 0.86], [1, f * 0.50]],
            [(a * k, w, g) for a, w, g in F],
            [[0, 0], [0.10, 0.7], [0.30, 1], [0.58, 0.55], [0.8, 0.16], [1, 0]],
            breath=[[0, b], [0.3, b * 0.6], [1, b]],
            rough=[[0, r * 0.6], [0.4, r], [1, r * 1.3]],
            rrate=74,
            jit=0.018,
            tilt=0.55,
            sub=0.35,
            scale=[[0, 0.60], [0.20, 0.95], [0.45, 1.16], [1, 0.70]],
            top=8000,
        )
        return np.tanh(1.8 * y / np.abs(y).max())

    out("dog1", room(woof(0.25, 520), 0.16, 0.12, 22), h=120)
    out("dog2", room(join([woof(0.20, 400, 0.86), woof(0.22, 430, 0.88) * 0.92], [0.12, 0]), 0.16, 0.12, 22), h=110)
    out("dog3", room(woof(0.17, 800, 1.15, 0.22, 0.30), 0.16, 0.12, 22), h=160)


@snd
def cat():
    F = [(980, 330, 1), (1750, 430, 1), (3000, 700, 0.38), (4700, 1100, 0.16)]

    def meow(d, p, s, am=None):
        return voice(
            d,
            p,
            F,
            am or [[0, 0], [0.10, 0.35], [0.30, 1], [0.62, 0.85], [0.88, 0.35], [1, 0]],
            breath=[[0, 0.03], [0.5, 0.06], [1, 0.16]],
            rough=0.05,
            rrate=40,
            jit=0.0035,
            shim=0.05,
            tilt=0.62,
            scale=s,
            vib=(5.5, 0.006),
            top=10000,
        )

    out(
        "cat1",
        room(
            meow(
                0.80, [[0, 540], [0.16, 668], [0.5, 660], [0.85, 628], [1, 520]], [[0, 0.52], [0.30, 1.06], [0.6, 1.0], [1, 0.56]]
            )
        ),
        h=260,
        fo=0.06,
    )
    out(
        "cat2",
        room(
            meow(
                0.92,
                [[0, 500], [0.2, 640], [0.55, 655], [0.85, 630], [1, 470]],
                [[0, 0.50], [0.38, 1.10], [0.7, 0.98], [1, 0.50]],
            )
        ),
        h=260,
        fo=0.06,
    )
    out(
        "cat3",
        room(
            join(
                [
                    voice(
                        0.16,
                        [[0, 420], [1, 520]],
                        F,
                        [[0, 0], [0.3, 0.4], [1, 0.25]],
                        breath=0.05,
                        rough=0.75,
                        rrate=27,
                        jit=0.004,
                        tilt=0.9,
                        scale=[[0, 0.5], [1, 0.55]],
                    ),
                    meow(0.62, [[0, 560], [0.2, 675], [0.6, 665], [1, 540]], [[0, 0.62], [0.3, 1.08], [1, 0.60]]),
                ],
                [0, 0],
            )
        ),
        h=260,
        fo=0.06,
    )


@snd
def sheep():
    F = [(740, 240, 1), (1180, 300, 0.95), (1850, 420, 0.8), (2800, 600, 0.55), (5200, 1300, 0.22)]
    b = lambda d, f, o, r=0.55: voice(
        d,
        [[0, f * 0.86], [0.2, f], [0.7, f * 1.05], [1, f * 0.90]],
        F,
        (
            [[0, 0], [0.08, 0.45], [o, 0.6], [min(0.96, o + 0.10), 1], [0.86, 0.85], [1, 0]]
            if o < 0.8
            else [[0, 0], [0.1, 1], [0.8, 0.8], [1, 0]]
        ),
        breath=0.12,
        rough=[[0, 0.25], [0.3, r], [1, r]],
        rrate=8.6,
        jit=0.006,
        tilt=0.35,
        sub=0.12,
        scale=[[0, 0.66], [max(0.08, o), 0.74], [min(0.95, o + 0.12), 1.06], [1, 0.98]],
        vib=(8.6, 0.024),
    )
    out("sheep1", room(b(1.05, 188, 0.28)), h=150, fo=0.08)
    out("sheep2", room(b(0.80, 168, 0.12, 0.6)), h=150, fo=0.12)
    out("sheep3", room(b(0.52, 146, 0.10, 0.5)), h=140)


@snd
def pig():
    F = [(430, 210, 1), (1040, 320, 0.72), (2250, 650, 0.30), (4100, 1300, 0.18)]
    g = (
        lambda d, f, a=1.0, r=0.85: np.tanh(
            1.8
            * (lambda y: y / np.abs(y).max())(
                voice(
                    d,
                    [[0, f * 0.8], [0.35, f * 1.15], [1, f * 0.75]],
                    F,
                    [[0, 0], [0.12, 1], [0.55, 0.7], [1, 0]],
                    breath=0.75,
                    rough=r,
                    rrate=46,
                    jit=0.06,
                    tilt=0.7,
                    sub=0.9,
                    scale=[[0, 0.78], [0.45, 1.18], [1, 0.82]],
                )
            )
        )
        * a
    )
    out("pig1", room(join([g(0.15, 118), g(0.12, 132, 0.95), g(0.13, 112, 0.7)], [0.10, 0.07, 0])), h=110)
    y = voice(
        0.36,
        [[0, 300], [0.3, 470], [0.7, 430], [1, 340]],
        [(760, 300, 1), (1850, 480, 0.8), (2700, 700, 0.45)],
        [[0, 0], [0.15, 0.8], [0.7, 0.7], [1, 0]],
        breath=0.3,
        rough=0.35,
        rrate=52,
        jit=0.02,
        tilt=0.6,
    )
    out("pig2", room(join([g(0.17, 120), y / np.abs(y).max() * 0.75], [0.05, 0])), h=110)
    out("pig3", room(join([g(0.13, 124), g(0.11, 140, 0.8)], [0.12, 0])), h=110)


@snd
def horse():
    F = [(700, 240, 1), (1500, 340, 0.9), (2700, 500, 0.6), (4100, 800, 0.3)]
    y = voice(
        1.75,
        [[0, 480], [0.07, 1020], [0.22, 1250], [0.45, 1080], [0.75, 760], [1, 430]],
        F,
        [[0, 0], [0.04, 0.8], [0.2, 1], [0.55, 0.9], [0.85, 0.45], [1, 0]],
        breath=[[0, 0.2], [0.6, 0.25], [1, 0.8]],
        rough=[[0, 0.1], [0.35, 0.45], [0.6, 0.85], [1, 0.9]],
        rrate=11.5,
        jit=0.016,
        tilt=0.75,
        sub=0.35,
        vib=(11.5, 0.035),
    )
    out("horse1", room(y), h=220)
    out(
        "horse2",
        room(
            puff(
                0.95,
                [(420, 500, 1), (1100, 900, 0.7), (2600, 1800, 0.35)],
                [[0, 0], [0.05, 1], [0.35, 0.7], [0.8, 0.35], [1, 0]],
                lambda t: 0.35 + 0.65 * np.abs(np.sin(np.pi * t * (23 - 8 * t))) ** 0.7,
            )
        ),
        h=110,
    )


@snd
def rabbit():
    out(
        "rabbit1",
        at(
            0.9,
            [
                (
                    0.02 + i * 0.105,
                    puff(0.055, [(2200, 1600, 1), (4200, 2600, 0.7)], [[0, 0], [0.3, 1], [1, 0]])
                    * (0.5 + 0.5 * np.sin(i * 1.3) ** 2),
                )
                for i in range(7)
            ],
        ),
        h=700,
        lvl=0.45,
    )
    th = (
        lambda a: np.sin(2 * np.pi * np.cumsum(cv([[0, 150], [1, 62]], int(0.12 * SR))) / SR)
        * np.exp(-np.arange(int(0.12 * SR)) / SR * 34)
        * a
        + puff(0.12, [(500, 700, 1)], [[0, 1], [0.2, 0.2], [1, 0]]) * 0.35 * a
    )
    out("rabbit2", room(at(0.6, [(0.02, th(1)), (0.24, th(0.8))])), h=60, lvl=0.7)


@snd
def lion():
    F = [(340, 240, 1), (820, 380, 0.95), (1500, 560, 0.6), (2600, 900, 0.3)]
    y = voice(
        2.1,
        [[0, 120], [0.16, 178], [0.45, 205], [0.72, 150], [1, 92]],
        F,
        [[0, 0], [0.12, 0.55], [0.26, 1], [0.62, 0.95], [0.85, 0.45], [1, 0]],
        breath=[[0, 0.5], [0.3, 0.55], [1, 0.8]],
        rough=[[0, 0.35], [0.3, 0.75], [1, 0.7]],
        rrate=27,
        jit=0.05,
        tilt=0.55,
        sub=0.9,
        scale=[[0, 0.82], [0.3, 1.12], [1, 0.80]],
    )
    y = np.tanh(2.4 * y / np.abs(y).max())
    g = (
        lambda a, d=0.42: np.tanh(
            2
            * voice(
                d,
                [[0, 130], [0.3, 158], [1, 95]],
                F,
                [[0, 0], [0.15, 1], [0.5, 0.7], [1, 0]],
                breath=0.8,
                rough=0.7,
                rrate=29,
                jit=0.05,
                tilt=0.6,
                sub=0.9,
                scale=[[0, 0.85], [0.3, 1.0], [1, 0.8]],
            )
        )
        * a
    )
    out("lion1", room(join([y, g(0.6), g(0.42)], [0.10, 0.18, 0]), 0.5, 0.25, 7), h=70)
    out("lion2", room(g(1, 0.62), 0.35, 0.2), h=70)


@snd
def tiger():
    F = [(260, 260, 1), (700, 520, 0.7), (1700, 1100, 0.45), (3200, 1600, 0.2)]
    out(
        "tiger1",
        room(
            puff(
                0.95,
                F,
                [[0, 0], [0.08, 0.8], [0.4, 1], [0.85, 0.5], [1, 0]],
                lambda t: np.clip(np.sin(2 * np.pi * 13.5 * t), 0, 1) ** 0.8 + 0.05,
            )
        ),
        h=90,
    )
    y = voice(
        1.35,
        [[0, 95], [0.25, 165], [0.5, 190], [1, 82]],
        [(420, 260, 1), (980, 420, 0.9), (1900, 700, 0.55), (3100, 1000, 0.3)],
        [[0, 0], [0.1, 0.5], [0.35, 1], [0.6, 0.9], [1, 0]],
        breath=0.8,
        rough=0.8,
        rrate=31,
        jit=0.06,
        tilt=0.5,
        sub=1,
        scale=[[0, 0.8], [0.4, 1.15], [1, 0.8]],
    )
    out("tiger2", room(np.tanh(2.6 * y / np.abs(y).max()), 0.45, 0.22, 8), h=80)


@snd
def snowleopard():
    F = [(420, 340, 1), (1200, 800, 0.7), (2600, 1500, 0.4)]
    out(
        "snowleopard1",
        room(
            puff(
                0.7, F, [[0, 0], [0.1, 0.9], [0.5, 1], [1, 0]], lambda t: np.clip(np.sin(2 * np.pi * 17 * t), 0, 1) ** 0.8 + 0.05
            )
        ),
        h=140,
    )
    out(
        "snowleopard2",
        room(
            voice(
                0.95,
                [[0, 360], [0.25, 560], [0.6, 520], [1, 330]],
                [(780, 260, 1), (1700, 420, 0.8), (3300, 800, 0.4)],
                [[0, 0], [0.12, 0.8], [0.45, 1], [1, 0]],
                breath=0.25,
                rough=0.3,
                rrate=34,
                jit=0.02,
                tilt=0.7,
                scale=[[0, 0.75], [0.4, 1.1], [1, 0.7]],
            ),
            0.6,
            0.3,
            6,
        ),
        h=180,
    )


@snd
def giraffe():
    out(
        "giraffe1",
        room(
            puff(
                0.8,
                [(520, 520, 1), (1500, 1300, 0.5)],
                [[0, 0], [0.08, 1], [0.3, 0.5], [1, 0]],
                lambda t: 0.6 + 0.4 * np.sin(2 * np.pi * 21 * t),
            )
        ),
        h=120,
        lvl=0.6,
    )
    y = voice(
        1.5,
        [[0, 88], [0.5, 98], [1, 86]],
        [(230, 120, 1), (480, 200, 0.8), (900, 300, 0.35)],
        [[0, 0], [0.2, 1], [0.8, 0.9], [1, 0]],
        breath=0.08,
        jit=0.006,
        tilt=0.6,
    )
    out("giraffe2", room(y), h=90, lvl=0.7)


@snd
def zebra():
    F = [(760, 280, 1), (1650, 420, 0.9), (3000, 700, 0.4)]
    a = lambda: voice(
        0.20,
        [[0, 560], [0.4, 980], [1, 700]],
        F,
        [[0, 0], [0.15, 1], [0.7, 0.8], [1, 0]],
        breath=0.35,
        rough=0.4,
        rrate=45,
        jit=0.03,
        tilt=0.6,
    )
    b = (
        lambda: voice(
            0.27,
            [[0, 520], [0.3, 470], [1, 330]],
            F,
            [[0, 0], [0.1, 0.8], [0.6, 0.6], [1, 0]],
            breath=1.0,
            rough=0.6,
            rrate=38,
            jit=0.04,
            tilt=0.7,
            scale=[[0, 0.9], [1, 0.7]],
        )
        * 0.7
    )
    out("zebra1", room(join([a(), b(), a(), b(), a() * 0.8, b() * 0.8], [0.03, 0.09, 0.03, 0.10, 0.03, 0])), h=220)
    out(
        "zebra2",
        room(
            puff(
                0.6,
                [(500, 500, 1), (1300, 1000, 0.6)],
                [[0, 0], [0.06, 1], [0.4, 0.5], [1, 0]],
                lambda t: 0.5 + 0.5 * np.abs(np.sin(np.pi * t * 22)),
            )
        ),
        h=130,
    )


@snd
def panda():
    F = [(620, 220, 1), (1350, 320, 0.9), (2500, 520, 0.5), (3800, 800, 0.2)]
    bl = lambda d, p, r: voice(
        d,
        [[0, p * 0.85], [0.2, p * 1.08], [0.7, p], [1, p * 0.8]],
        F,
        [[0, 0], [0.1, 0.9], [0.7, 0.85], [1, 0]],
        breath=0.14,
        rough=r,
        rrate=11,
        jit=0.012,
        tilt=0.8,
        vib=(11, 0.03),
    )
    out("panda1", room(bl(0.95, 400, 0.6)), h=180)
    out("panda2", room(join([bl(0.35, 440, 0.45), bl(0.5, 410, 0.6)], [0.12, 0])), h=180)


@snd
def fox():
    F = [(900, 320, 1), (1900, 480, 0.9), (3200, 800, 0.45)]
    b = lambda k: voice(
        0.17,
        [[0, 520 * k], [0.3, 900 * k], [1, 480 * k]],
        F,
        [[0, 0], [0.12, 1], [0.5, 0.7], [1, 0]],
        breath=0.5,
        rough=0.35,
        rrate=60,
        jit=0.03,
        tilt=0.6,
        scale=[[0, 0.8], [0.35, 1.1], [1, 0.75]],
    )
    out("fox1", room(join([b(1), b(1.04), b(0.98)], [0.13, 0.14, 0]), 0.45, 0.22, 8), h=260)
    out(
        "fox2",
        room(
            voice(
                0.75,
                [[0, 700], [0.2, 1150], [0.6, 1050], [1, 620]],
                F,
                [[0, 0], [0.1, 0.9], [0.6, 0.8], [1, 0]],
                breath=0.5,
                rough=0.7,
                rrate=48,
                jit=0.045,
                tilt=0.5,
                sub=0.6,
            ),
            0.45,
            0.22,
            8,
        ),
        h=300,
    )


@snd
def redpanda():
    F = [(1200, 400, 1), (2500, 700, 0.9), (4400, 1200, 0.4)]
    c = lambda k, d=0.085: voice(
        d,
        [[0, 900 * k], [0.4, 1450 * k], [1, 1050 * k]],
        F,
        [[0, 0], [0.2, 1], [0.6, 0.8], [1, 0]],
        breath=0.22,
        rough=0.25,
        rrate=70,
        jit=0.015,
        tilt=0.7,
    )
    out("redpanda1", room(join([c(1 + 0.05 * np.sin(i * 2.1)) * (0.6 + 0.08 * i) for i in range(6)], 0.045)), h=400)
    out("redpanda2", room(join([c(0.72, 0.13), c(0.78, 0.15), c(0.7, 0.18)], 0.07)), h=300)


@snd
def pangolin():
    out(
        "pangolin1",
        at(
            1.2,
            [
                (0.02 + i * 0.16, puff(0.12, [(1500, 1200, 1), (3600, 2200, 0.6)], [[0, 0], [0.35, 1], [1, 0]]) * (1 - 0.08 * i))
                for i in range(6)
            ],
        ),
        h=500,
        lvl=0.5,
    )
    out("pangolin2", puff(0.7, [(1900, 1500, 1), (4400, 2600, 0.7)], [[0, 0], [0.1, 1], [0.5, 0.6], [1, 0]]), h=500, lvl=0.5)


@snd
def okapi():
    c = (
        lambda a: voice(
            0.22,
            [[0, 190], [0.3, 240], [1, 150]],
            [(480, 300, 1), (1200, 600, 0.7), (2500, 1200, 0.35)],
            [[0, 0], [0.08, 1], [0.4, 0.5], [1, 0]],
            breath=1.1,
            rough=0.5,
            rrate=40,
            jit=0.03,
            tilt=0.8,
        )
        * a
    )
    out("okapi1", room(join([c(1), c(0.8)], [0.16, 0])), h=130, lvl=0.75)


@snd
def rhino():
    out(
        "rhino1",
        room(
            puff(
                0.85,
                [(300, 320, 1), (900, 700, 0.6), (2200, 1600, 0.3)],
                [[0, 0], [0.05, 1], [0.35, 0.6], [1, 0]],
                lambda t: 0.45 + 0.55 * np.abs(np.sin(np.pi * t * 19)),
            )
        ),
        h=80,
    )
    out(
        "rhino2",
        room(
            voice(
                0.62,
                [[0, 620], [0.3, 880], [0.7, 820], [1, 560]],
                [(900, 300, 1), (2100, 600, 0.7), (3600, 900, 0.3)],
                [[0, 0], [0.15, 0.9], [0.7, 0.8], [1, 0]],
                breath=0.2,
                rough=0.15,
                rrate=30,
                jit=0.02,
                tilt=1.2,
            )
        ),
        h=250,
        lvl=0.7,
    )


@snd
def gharial():
    out("gharial1", puff(1.3, [(1300, 1500, 1), (3600, 2800, 0.8)], [[0, 0], [0.12, 1], [0.6, 0.75], [1, 0]]), h=300, lvl=0.6)
    n = 1.5
    bz = voice(
        1.4,
        [[0, 62], [0.5, 74], [1, 60]],
        [(180, 140, 1), (420, 260, 0.9), (900, 500, 0.4)],
        [[0, 0], [0.15, 1], [0.8, 0.9], [1, 0]],
        breath=0.15,
        rough=0.5,
        rrate=26,
        jit=0.02,
        tilt=0.3,
    )
    b = bubbles(1.4, 46, 260, 1100)
    m = max(len(bz), len(b))
    out("gharial2", np.pad(bz, (0, m - len(bz))) * 0.8 + np.pad(b, (0, m - len(b))) * 0.5, h=80)


@snd
def shoebill():
    def knock(a):
        n = int(0.045 * SR)
        t = np.arange(n) / SR
        f = rng.uniform(0.96, 1.04)
        return a * (
            np.sin(2 * np.pi * 760 * f * t) * np.exp(-t * 120)
            + 0.8 * np.sin(2 * np.pi * 1480 * f * t) * np.exp(-t * 170)
            + 0.35 * np.sin(2 * np.pi * 2900 * f * t) * np.exp(-t * 260)
            + 0.5 * N(size=n) * np.exp(-t * 700)
        )

    L = []
    t = 0.02
    for i in range(26):
        L.append((t, knock(0.55 + 0.45 * np.sin(np.pi * i / 26))))
        t += 0.105 - 0.055 * np.sin(np.pi * min(1, i / 20)) + rng.uniform(-0.004, 0.004)
    out("shoebill1", room(at(t + 0.1, L), 0.35, 0.22), h=250)


@snd
def penguin():
    F = [(900, 500, 1), (1900, 700, 1), (3100, 900, 0.7), (4600, 1200, 0.35)]

    def call(syl, k):
        return join(
            [
                voice(
                    d,
                    [[0, 440 * k], [0.2, 520 * k], [0.8, 500 * k], [1, 430 * k]],
                    F,
                    [[0, 0], [0.1, 1], [0.8, 0.9], [1, 0]],
                    breath=0.12,
                    jit=0.008,
                    tilt=0.25,
                    split=0.085,
                    rough=0.2,
                    rrate=60,
                )
                for d in syl
            ],
            0.035,
        )

    out("penguin1", room(call([0.12, 0.10, 0.16, 0.10, 0.10, 0.30, 0.10, 0.34], 1), 0.4, 0.2, 8), h=350)
    out("penguin2", room(call([0.10, 0.28], 1.12), 0.4, 0.2, 8), h=350)


# ---- under water ----
@snd
def dolphin():
    def wh(d, p, a=1):
        n = int(d * SR)
        f = cv(p, n)
        ph = np.cumsum(f) / SR * 2 * np.pi
        return a * (np.sin(ph) + 0.18 * np.sin(2 * ph) * (f < 7000)) * np.sin(np.pi * np.linspace(0, 1, n)) ** 0.45

    def cl(n, r0, r1):
        t = 0.0
        L = []

    clicks = lambda d, r0, r1: at(
        d + 0.05,
        [
            (q, flt(np.r_[1, np.zeros(250)] * 1.0, 3000, 12000) * 9 * rng.uniform(0.6, 1))
            for q in np.cumsum(1 / np.linspace(r0, r1, int((r0 + r1) / 2 * d)))
        ],
    )
    out(
        "dolphin1",
        sea(
            join(
                [wh(0.42, [[0, 4200], [0.35, 7600], [0.6, 6200], [1, 8800]]), wh(0.36, [[0, 5200], [0.5, 8600], [1, 5600]], 0.8)],
                [0.07, 0],
            ),
            0.7,
            0.22,
            7000,
        ),
        h=1500,
        lvl=0.6,
    )
    out(
        "dolphin2",
        sea(join([clicks(0.55, 26, 120) * 0.8, wh(0.30, [[0, 5000], [0.6, 9000], [1, 7600]], 0.9)], [0.0, 0]), 0.6, 0.2, 7000),
        h=1500,
        lvl=0.6,
    )
    q = lambda k: voice(
        0.07,
        [[0, 1500 * k], [0.5, 2300 * k], [1, 1600 * k]],
        [(2400, 900, 1), (5200, 1500, 0.8)],
        [[0, 0], [0.2, 1], [1, 0]],
        breath=0.05,
        rough=0.5,
        rrate=120,
        tilt=0.4,
    )
    out("dolphin3", sea(join([q(1 + 0.03 * i) for i in range(7)], 0.03), 0.5, 0.18, 7000), h=1200, lvl=0.6)


@snd
def orca():
    F = [(1300, 700, 1), (2900, 1100, 0.8), (5200, 1800, 0.4)]
    c = lambda d, p: voice(
        d, p, F, [[0, 0], [0.08, 1], [0.8, 0.85], [1, 0]], breath=0.02, jit=0.004, tilt=0.45, split=0.012, rough=0.15, rrate=70
    )
    out(
        "orca1",
        sea(
            join(
                [c(0.55, [[0, 640], [0.3, 760], [0.75, 980], [1, 1500]]), c(0.38, [[0, 900], [0.5, 1050], [1, 720]])], [0.16, 0]
            ),
            1.3,
            0.4,
            5000,
        ),
        h=300,
    )
    out("orca2", sea(c(0.8, [[0, 1250], [0.2, 820], [0.7, 860], [1, 1650]]), 1.3, 0.4, 5000), h=300)


@snd
def humpback():
    F = [(320, 260, 1), (800, 420, 0.7), (1700, 800, 0.3)]
    m = lambda d, p, r=0: voice(
        d, p, F, [[0, 0], [0.18, 1], [0.75, 0.9], [1, 0]], breath=0.02, jit=0.004, tilt=0.8, rough=r, rrate=24
    )
    out(
        "humpback1",
        sea(
            join(
                [m(1.35, [[0, 190], [0.35, 260], [0.8, 420], [1, 640]]), m(1.0, [[0, 340], [0.4, 300], [1, 170]], 0.35)],
                [0.22, 0],
            ),
            2.2,
            0.65,
            2600,
        ),
        h=110,
        fo=0.4,
    )
    out(
        "humpback2",
        sea(
            join([m(0.55, [[0, 420], [0.5, 700], [1, 980]]), m(1.1, [[0, 240], [0.6, 190], [1, 130]], 0.4)], [0.2, 0]),
            2.0,
            0.65,
            2600,
        ),
        h=110,
        fo=0.4,
    )


@snd
def quiet():
    wo = lambda d, a, b: sea(
        lp(N(size=int(d * SR)), 700) * cv([[0, 0], [0.35, 1], [1, 0]], int(d * SR)) * (1 + 0.3 * slow(int(d * SR), 5)),
        0.8,
        0.4,
        900,
    )
    x = wo(1.5, 0, 0)
    b = bubbles(1.3, 26, 220, 760)
    m = max(len(x), len(b))
    out("whaleshark1", np.pad(x / np.abs(x).max(), (0, m - len(x))) + 0.6 * np.pad(b, (0, m - len(b))), h=90, lvl=0.6, fo=0.3)
    out("manta1", wo(1.3, 0, 0), h=90, lvl=0.55, fo=0.3)
    out("turtle1", sea(bubbles(0.95, 24, 380, 1300), 0.5, 0.25, 3000), h=150, lvl=0.55)
    out(
        "octopus1",
        sea(join([lp(N(size=int(0.35 * SR)), 1500) * cv([[0, 0], [0.1, 1], [1, 0]], int(0.35 * SR)) * 0.5], 0), 0.4, 0.3, 1800),
        h=120,
        lvl=0.6,
    )
    out("octopus2", bubbles(0.6, 12, 420, 1500), h=200, lvl=0.5)
    out(
        "clownfish1",
        at(0.75, [(0.02 + i * 0.085 + rng.uniform(0, 0.01), bubble(rng.uniform(560, 700), 0.045, 1.15, 1)) for i in range(7)]),
        h=200,
        lvl=0.5,
    )
    out(
        "axolotl1",
        at(0.7, [(0.03, bubble(420, 0.13, 2.2)), (0.27, bubble(620, 0.10, 2.0, 0.8)), (0.42, bubble(820, 0.08, 1.8, 0.5))]),
        h=150,
        lvl=0.5,
    )


@snd
def fx():
    def crunch(a, wet=0):
        n = int(0.17 * SR)
        y = np.zeros(n)

    def bite(dry, d=0.16):
        n = int(d * SR)
        y = np.zeros(n)
        for _ in range(int(26 * dry) + 8):
            k = int(rng.beta(1.6, 3) * n * 0.85)
            m = min(n - k, int(rng.uniform(0.002, 0.010) * SR))
            y[k : k + m] += N(size=m) * np.exp(-np.linspace(0, 5, m)) * rng.uniform(0.3, 1)
        return flt(y, 500, 6500) * 1.0 + (1 - dry) * flt(N(size=n), 250, 1500) * cv([[0, 0], [0.3, 1], [1, 0]], n) * 0.6

    out(
        "munch",
        room(join([bite(0.5) * a for a in (1, 0.8, 0.9, 0.7, 0.6)], [0.21, 0.22, 0.21, 0.23, 0]), 0.12, 0.1),
        h=180,
        lvl=0.6,
    )
    out("crunch", room(join([bite(1.4) * a for a in (1, 0.85, 0.7, 0.6)], [0.2, 0.21, 0.22, 0]), 0.12, 0.1), h=250, lvl=0.65)
    out("gulp", at(0.5, [(0.02, bubble(300, 0.10, 1.9)), (0.15, bubble(210, 0.13, 2.6, 0.8))]), h=100, lvl=0.6)
    out("bubbles", bubbles(1.0, 30, 420, 1700), h=200, lvl=0.5)
    out("pop", bubble(700, 0.06, 2.4), h=200, lvl=0.5)

    def bar(f, a=1):
        n = int(0.8 * SR)
        t = np.arange(n) / SR
        return a * (
            np.sin(2 * np.pi * f * t) * np.exp(-t * 7)
            + 0.32 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 17)
            + 0.10 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 34)
        )

    out(
        "friend",
        room(at(1.5, [(0.0, bar(523.3)), (0.13, bar(659.3)), (0.26, bar(784)), (0.42, bar(1046.5))]), 0.4, 0.15),
        h=200,
        lvl=0.6,
    )
    out("whoosh", flt(N(size=int(0.5 * SR)), 500, 2600) * cv([[0, 0], [0.45, 1], [1, 0]], int(0.5 * SR)) ** 2, h=250, lvl=0.35)
    th = int(0.5 * SR)
    out(
        "thud",
        np.sin(2 * np.pi * np.cumsum(cv([[0, 130], [0.3, 70], [1, 48]], th)) / SR) * np.exp(-np.arange(th) / SR * 11)
        + flt(N(size=th), 200, 1100) * np.exp(-np.arange(th) / SR * 26) * 0.4,
        h=50,
        lvl=0.7,
    )
    n = int(0.8 * SR)
    out(
        "squelch",
        flt(N(size=n), 260, 1500) * np.clip(np.sin(2 * np.pi * 5.2 * np.arange(n) / SR), 0, 1) * 0.6
        + bubbles(0.7, 16, 240, 700)[:n] * 0.8,
        h=150,
        lvl=0.5,
    )


@snd
def elephant():
    """trumpets and a rumble; also the cat's purr and the splash of water"""
    from scipy.io import wavfile

    def fin(x, hp=70, fi=0.006, fo=0.05):
        x = sg.sosfiltfilt(sg.butter(2, hp, "hp", fs=SR, output="sos"), x)
        n = int(fi * SR)
        m = int(fo * SR)
        x[:n] *= np.linspace(0, 1, n)
        x[-m:] *= np.linspace(1, 0, m) ** 1.5
        return x / np.abs(x).max() * 0.89

    out = save
    rng = np.random.default_rng(3)

    def lp(x, f):
        return sg.sosfiltfilt(sg.butter(2, f, fs=SR, output="sos"), x)

    def bp(x, a, b):
        return sg.sosfiltfilt(sg.butter(2, [a, b], "bp", fs=SR, output="sos"), x)

    def curve(p, n):
        t = np.linspace(0, 1, n)
        a = np.array(p, float)
        return np.interp(t, a[:, 0], a[:, 1])

    def room(x, d=0.35, g=0.22):
        n = int(d * SR)
        ir = rng.normal(size=n) * np.exp(-np.arange(n) / SR * 9)
        ir = lp(ir, 3800)
        ir /= np.sqrt((ir**2).sum())
        y = np.r_[x, np.zeros(n)]
        c = sg.fftconvolve(x, ir)
        y[: len(c)] += g * c
        return y

    def trumpet(dur, f, a, seed=0):
        n = int(dur * SR)
        f0 = curve(f, n)
        j = lp(rng.normal(size=n), 35)
        j /= j.std()
        f0 = f0 * (1 + 0.022 * j + 0.018 * np.sin(2 * np.pi * 6.3 * np.arange(n) / SR) * curve([[0, 0], [0.4, 1], [1, 1]], n))
        ph = np.cumsum(f0) / SR
        s = 2 * (ph % 1) - 1
        s = 0.7 * s + 0.5 * (2 * ((ph * 1.006 + 0.2) % 1) - 1)
        sub = np.sin(np.pi * ph * 2 * 0.5)  # brassy, slightly split tone
        s = np.tanh(2.6 * (s + 0.35 * sub * curve([[0, 1], [0.3, 0.2], [0.8, 0.2], [1, 1]], n)))
        nz = rng.normal(size=n)
        gate = 0.5 + 0.5 * np.sin(2 * np.pi * ph)
        y = (
            0.35 * bp(s, 350, 1100)
            + 1.0 * bp(s, 900, 2300)
            + 0.75 * bp(s, 2300, 4300)
            + 0.28 * bp(s, 4300, 8000)
            + bp(nz, 1200, 7000) * 0.42 * gate
        )
        y *= curve(a, n) * (1 + 0.18 * lp(rng.normal(size=n), 60) / 0.05 * 0.02)
        return np.tanh(1.5 * y / np.abs(y).max())

    out(
        "elephant1",
        fin(
            room(
                trumpet(
                    1.25,
                    [[0, 330], [0.10, 470], [0.28, 640], [0.6, 690], [0.82, 600], [1, 400]],
                    [[0, 0], [0.05, 0.5], [0.16, 0.9], [0.6, 1], [0.85, 0.75], [1, 0]],
                )
            ),
            200,
        ),
    )
    out(
        "elephant2",
        fin(room(trumpet(0.62, [[0, 420], [0.2, 610], [0.6, 720], [1, 540]], [[0, 0], [0.1, 0.9], [0.6, 1], [1, 0]])), 200),
    )
    n = int(1.5 * SR)
    f0 = curve([[0, 24], [0.4, 31], [1, 22]], n) * (1 + 0.03 * lp(rng.normal(size=n), 12) / 0.03 * 0.3)
    ph = np.cumsum(f0) / SR
    p = np.exp(-(ph % 1) * 9) * 2 - 0.2
    y = (
        bp(p, 55, 190) * 1.0
        + bp(p, 190, 520) * 1.6
        + bp(p, 520, 1100) * 0.7
        + bp(rng.normal(size=n), 150, 700) * 0.10 * (np.exp(-(ph % 1) * 5))
    )
    y *= curve([[0, 0], [0.2, 1], [0.7, 0.9], [1, 0]], n)
    out("elephant3", fin(room(y / np.abs(y).max(), 0.3, 0.12), 60))
    # purr
    n = int(2.4 * SR)
    r = 25 + 2 * np.sin(np.arange(n) / SR * 2 * np.pi / 2.4)
    ph = np.cumsum(r) / SR
    p = np.exp(-(ph % 1) * 11)
    y = bp(p, 90, 420) * 1.2 + bp(rng.normal(size=n), 180, 1500) * 0.5 * np.exp(-(((ph % 1) - 0.12) ** 2) / 0.012)
    y *= curve([[0, 0], [0.12, 1], [0.44, 0.95], [0.5, 0.35], [0.56, 0.8], [0.9, 0.7], [1, 0]], n)
    out("purr", fin(y / np.abs(y).max(), 80))
    # splash of water for the trunk
    n = int(1.2 * SR)
    nz = rng.normal(size=n)
    y = (
        bp(nz, 900, 6500)
        * curve([[0, 0], [0.06, 1], [0.6, 0.7], [1, 0]], n)
        * (1 + 0.6 * lp(rng.normal(size=n), 30) / 0.045 * 0.3)
    )
    for _ in range(60):
        t = rng.integers(int(0.25 * SR), n - 2400)
        f = rng.uniform(700, 2600)
        k = np.arange(1600) / SR
        y[t : t + 1600] += 0.9 * np.sin(2 * np.pi * (f * k + f * 2.2 * k * k)) * np.exp(-k * 90) * rng.uniform(0.2, 0.7)
    out("water", fin(y / np.abs(y).max(), 300))


def main():
    global OUT
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("names", nargs="*", help="which voices; none means all")
    p.add_argument("--out", default=OUT)
    a = p.parse_args()
    OUT = a.out
    os.makedirs(OUT, exist_ok=True)
    for k in a.names or V:
        seed(k)
        V[k]()
    print(len(made), "sounds written to", OUT)


if __name__ == "__main__":
    main()

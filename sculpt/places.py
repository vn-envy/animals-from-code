"""Paints the backdrops (19:13, horizon at 59% of the height) and the tiling ground textures.

python3 sculpt/places.py                  all 25, into library/places/
python3 sculpt/places.py savanna g_mud    only these
"""

import argparse, math, os
import numpy as np, cv2

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "library", "places")
W, H = 1536, 1050
HZ = 620
rng = np.random.default_rng(1)


def seed(s):
    global rng
    rng = np.random.default_rng(s)


def R(a, b):
    return rng.uniform(a, b)


def C(h):
    h = h.lstrip("#")
    return np.array([int(h[i : i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


def fbm(w, h, sx, sy=None, oct=5, gain=0.5):
    sy = sy or sx
    out = np.zeros((h, w), np.float32)
    a = 1
    t = 0
    for o in range(oct):
        gw, gh = max(2, int(w / sx * 2**o) + 3), max(2, int(h / sy * 2**o) + 3)
        if gw > w * 1.5 or (h > 1 and gh > h * 1.5):
            break
        if h == 1:
            gh = 3
        out += a * (
            np.interp(np.linspace(0, gw - 1, w), np.arange(gw), rng.random(gw)).astype(np.float32)[None]
            if h == 1
            else cv2.resize(rng.random((gh, gw)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
        )
        t += a
        a *= gain
    return out / t


def sm(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def ramp(v, cols):
    n = len(cols) - 1
    c = np.array([C(x) for x in cols])
    v = np.clip(v, 0, 0.9999) * n
    i = v.astype(int)
    f = (v - i)[..., None]
    return (c[i] * (1 - f) + c[i + 1] * f).astype(np.float32)


def BGR(c):
    return tuple(float(v) * 255 for v in np.asarray(c))


Y, X = np.mgrid[0:H, 0:W].astype(np.float32)


def mix(im, c, a):
    return im * (1 - a[..., None]) + c * a[..., None]


def sky(cols, clouds=0.0, ccol="#ffffff", shade="#b9c9d8", scale=420, y0=0, y1=HZ, th=0.52, soft=0.16):
    im = ramp((Y - y0) / (y1 - y0), cols)
    if clouds:
        pv = 1 + 2.2 * np.clip(Y / HZ, 0, 1)
        d = fbm(W, H, scale, scale * 0.42, 7, 0.55)
        d = d - 0.05 * np.sin(X / 300 + 2)
        a = sm(th, th + soft, d) * clouds * sm(HZ + 10, HZ - 120, Y)
        l = np.clip(0.55 + (d - np.roll(np.roll(d, 26, 0), -18, 1)) * 5.5, 0, 1)[..., None]
        im = mix(im, C(shade) * (1 - l) + C(ccol) * l, a)
    return im


def glow(im, x, y, r, c, k=1):
    k *= 0.62
    d = np.hypot(X - x, (Y - y)) / r
    a = np.exp(-d * d * 2.2) * k
    return im + C(c) * a[..., None] * (1.02 - im * 0.55)


def prof(y, amp, sx, oct=6, gain=0.5):
    return y - amp * (fbm(W, 1, sx, 1, oct, gain)[0] - 0.5) * 2


def ridge(im, p, cols, tex=60, k=0.5, light=1, sy=None):
    a = np.clip(Y - p[None], 0, 1)
    n = fbm(W, H, tex, sy or tex, 5, 0.6)
    d = (Y - p[None]) / (H * 0.25)
    s = n - np.roll(n, -6, 1) * light
    c = ramp(np.clip(0.5 + (n - 0.5) * k * 1.6 + s * k * 2.2 - d * 0.25, 0, 1), cols)
    return mix(im, c, a)


def peaks(im, y, amp, sx, rock, snow, haze, hz, seedv=0):
    p = prof(y, amp, sx, 8, 0.56)
    a = np.clip(Y - p[None], 0, 1)
    q = fbm(W, H, 190, 260, 7, 0.60)
    rg = 1 - np.abs(q - 0.5) * 2
    dx = np.roll(rg, -5, 1) - np.roll(rg, 5, 1)
    lit = np.clip(0.5 + dx * 7, 0, 1)
    c = ramp(lit, rock)
    e = (Y - p[None]) / amp
    sn = sm(1.15, 0.2, e + (fbm(W, H, 46, 60, 4) - 0.5) * 1.6) * sm(0.08, 0.42, lit + 0.12)
    c = c * (1 - sn[..., None]) + ramp(lit, snow) * sn[..., None]
    c = c * (1 - hz) + C(haze) * hz
    return mix(im, c, a)


def field(im, y, cols, k=1.0, sx=1.0):  # flat land running away to the horizon
    d = np.maximum(Y - y, 0.6)
    u = np.abs((X - W / 2 + 90000 * d / 1131 * 0 + 0.5) / d * 17 * sx + 4000)
    v = 19200 / d
    g = 512
    t = np.block([[(q := fbm(g // 2, g // 2, 34, 34, 6, 0.62)), q[:, ::-1]], [q[::-1], q[::-1, ::-1]]])
    t = (t - t.min()) / (t.max() - t.min())
    n = cv2.remap(
        t, np.mod(u, g).astype(np.float32), np.mod(v, g).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP
    )
    far = sm(0, 50, Y - y)
    n = 0.5 + (n - 0.5) * far * k
    return mix(im, ramp(n * 0.75 + 0.25 * np.clip((Y - y) / (H - y), 0, 1), cols), np.clip(Y - y, 0, 1))


class Leaves:  # foliage: thousands of dabs lit from one side
    def __init__(s, im):
        s.im = (np.clip(im, 0, 1) * 255).astype(np.uint8).copy()

    def dab(s, x, y, r, c, ang=0, q=0.6):
        if -60 < x < W + 60 and -60 < y < H + 60:
            cv2.ellipse(
                s.im,
                (int(x * 8), int(y * 8)),
                (max(4, int(r * 8)), max(3, int(r * q * 8))),
                ang,
                0,
                360,
                tuple(float(v) * 255 for v in np.clip(c, 0, 1)),
                -1,
                cv2.LINE_AA,
                3,
            )

    def puff(s, x, y, rx, ry, cols, n, size, light=(-0.5, -0.8), flat=0):
        cs = [C(c) for c in cols]
        P = []
        for _ in range(n):
            a = R(0, 6.283)
            d = np.sqrt(R(0, 1))
            px, py = np.cos(a) * d, np.sin(a) * d
            if flat and py > flat:
                py = flat * R(0.6, 1)
            P.append((px, py))
        P.sort(key=lambda p: p[0] * light[0] + p[1] * light[1])
        for px, py in P:
            l = np.clip(0.45 + 0.42 * (px * light[0] + py * light[1]) + R(-0.22, 0.22), 0, 0.999) * (len(cs) - 1)
            i = int(l)
            f = l - i
            s.dab(
                x + px * rx + R(-4, 4),
                y + py * ry + R(-4, 4),
                size * R(0.5, 1.3),
                cs[i] * (1 - f) + cs[min(i + 1, len(cs) - 1)] * f,
                R(0, 180),
                R(0.35, 0.8),
            )

    def limb(s, pts, w0, w1, c, c2=None):
        pts = np.array(pts, float)
        n = 40
        t = np.linspace(0, 1, n)
        k = len(pts) - 1
        B = sum(np.outer(math.comb(k, i) * t**i * (1 - t) ** (k - i), pts[i]) for i in range(k + 1))
        for j in range(n - 1):
            w = w0 + (w1 - w0) * t[j]
            cv2.line(
                s.im,
                tuple(int(v * 8) for v in B[j]),
                tuple(int(v * 8) for v in B[j + 1]),
                BGR(C(c)),
                max(1, int(w)),
                cv2.LINE_AA,
                3,
            )
            if c2 is not None and w > 3:
                o = w * 0.26
                cv2.line(
                    s.im,
                    (int((B[j][0] - o) * 8), int(B[j][1] * 8)),
                    (int((B[j + 1][0] - o) * 8), int(B[j + 1][1] * 8)),
                    BGR(C(c2)),
                    max(1, int(w * 0.32)),
                    cv2.LINE_AA,
                    3,
                )
        return B

    def tree(s, x, y, h, cols, bark=("#4a3626", "#7a5c40"), w=0.05, wide=0.42, n=520, size=7, low=0.35):
        s.limb([(x, y), (x + R(-0.05, 0.05) * h, y - h * 0.4), (x + R(-0.06, 0.06) * h, y - h * 0.75)], h * w, h * w * 0.4, *bark)
        for _ in range(4):
            a = R(-1, 1)
            s.limb(
                [(x, y - h * R(0.35, 0.55)), (x + a * h * 0.2, y - h * 0.65), (x + a * h * wide * 0.8, y - h * R(0.65, 0.85))],
                h * w * 0.45,
                h * w * 0.12,
                *bark,
            )
        for _ in range(9):
            a, b = R(-1, 1), R(0, 1)
            s.puff(
                x + a * h * wide * 0.68 * (1 - 0.4 * b),
                y - h * (low + (1 - low) * (0.25 + 0.62 * b)),
                h * R(0.13, 0.22),
                h * R(0.10, 0.16),
                cols,
                n // 9,
                size,
            )

    def acacia(s, x, y, h, cols):
        B = s.limb(
            [(x, y), (x + h * 0.03, y - h * 0.45), (x + h * R(-0.08, 0.08), y - h * 0.72)],
            h * 0.055,
            h * 0.032,
            "#4e3a22",
            "#8a6c42",
        )
        tx, ty = B[-1]
        for a in np.linspace(-1, 1, 7):
            s.limb(
                [(tx, ty), (tx + a * h * 0.16, ty - h * 0.10), (tx + a * h * 0.44, ty - h * (0.24 - 0.05 * abs(a)))],
                h * 0.024,
                h * 0.007,
                "#4e3a22",
                "#8a6c42",
            )
        for i in range(12):
            a = R(-1, 1)
            s.puff(
                tx + a * h * 0.46,
                ty - h * (0.25 - 0.05 * a * a) + R(-0.02, 0.02) * h,
                h * 0.15,
                h * 0.052,
                cols,
                85,
                h * 0.018,
                flat=0.35,
            )

    def palm(s, x, y, h, lean, cols):
        B = s.limb(
            [(x, y), (x + lean * h * 0.12, y - h * 0.5), (x + lean * h * 0.42, y - h * 0.95)],
            h * 0.05,
            h * 0.028,
            "#6b5138",
            "#b6946a",
        )
        tx, ty = B[-1]
        for a in np.linspace(-3.5, 0.36, 13):
            a += R(-0.1, 0.1)
            L = h * R(0.36, 0.46)
            ex, ey = tx + np.cos(a) * L, ty + np.sin(a) * L * 0.55 + h * 0.20
            mx, my = tx + np.cos(a) * L * 0.55, ty + np.sin(a) * L * 0.62 - h * 0.05
            P = s.limb([(tx, ty), (mx, my), (ex, ey)], 3, 1, "#5d7a34")
            for j in range(3, 40):
                q = j / 40
                ln = h * 0.10 * np.sin(np.pi * min(1, q * 0.9 + 0.1))
                d = P[min(j + 1, 39)] - P[j - 1]
                d /= np.linalg.norm(d) + 1e-6
                for sd in (-1, 1):
                    c = C(cols[int(R(0, len(cols)))])
                    e = P[j] + (d * 0.8 + np.array([-d[1], d[0]]) * sd * 0.55 + np.array([0, 0.65])) * ln
                    cv2.line(s.im, tuple(int(v * 8) for v in P[j]), tuple(int(v * 8) for v in e), BGR(c), 2, cv2.LINE_AA, 3)

    def conifer(s, x, y, h, cols):
        for i in range(int(h * 1.4)):
            q = R(0, 1) ** 0.7
            ww = h * 0.20 * q
            dx = R(-1, 1)
            l = np.clip(0.5 - dx * 0.4 + R(-0.25, 0.25), 0, 0.999) * (len(cols) - 1)
            s.dab(
                x + dx * ww,
                y - h * (1 - q) + abs(dx) * h * 0.04,
                h * 0.03 * R(0.5, 1.2),
                C(cols[int(l)]),
                R(-20, 20) + dx * 28,
                0.35,
            )

    def out(s):
        return s.im.astype(np.float32) / 255


def lens(im, r, hi=0.0):  # out-of-focus: a disc, in linear light, with bright points kept bright
    if r < 1:
        return im
    l = np.clip(im, 0, 1) ** 2.2
    L = l.mean(2, keepdims=True)
    Lb = cv2.GaussianBlur(L, (0, 0), 26)[..., None]
    l = l * (1 + hi * 3.2 * sm(0.10, 0.38, L - Lb))
    r = r * 2.0
    k = int(r) * 2 + 1
    d = np.hypot(*np.mgrid[-(k // 2) : k // 2 + 1, -(k // 2) : k // 2 + 1])
    K = np.clip(r + 0.5 - d, 0, 1).astype(np.float32)
    K /= K.sum()
    l = cv2.filter2D(l, -1, K, borderType=cv2.BORDER_REFLECT)
    return np.clip(l, 0, 1) ** (1 / 2.2)


def rays(im, x, y, c, k, n=16, spread=1.2, length=900, base=1.57):
    a = np.arctan2(Y - y, X - x)
    d = np.hypot(X - x, Y - y)
    s = np.zeros_like(X)
    for i in range(n):
        m = base + R(-spread, spread) / 2
        w = R(0.012, 0.05)
        s += np.exp(-(((a - m) / w) ** 2)) * R(0.3, 1)
    return im + C(c) * (np.clip(s, 0, 1.6) * np.exp(-d / length) * k)[..., None]


def grade(im, sat=0.90, con=1.0):
    g = im.mean(2, keepdims=True)
    return np.clip((g + (im - g) * sat - 0.5) * con + 0.5, 0, 1)


def bokeh(im, n, y0, y1, c, r, k=0.35):
    o = im.copy()
    for _ in range(n):
        x, y, q = R(0, W), R(y0, y1), R(r * 0.4, r)
        d = np.hypot(
            X[max(0, int(y - q - 2)) : int(y + q + 2), max(0, int(x - q - 2)) : int(x + q + 2)] - x,
            Y[max(0, int(y - q - 2)) : int(y + q + 2), max(0, int(x - q - 2)) : int(x + q + 2)] - y,
        )
        q = max(q, 1)
        a = (np.clip(q - d, 0, 1) * (0.65 + 0.35 * sm(q * 0.6, q, d)) * R(0.25, 1) * k)[..., None]
        s = o[max(0, int(y - q - 2)) : int(y + q + 2), max(0, int(x - q - 2)) : int(x + q + 2)]
        s += (C(c) - s) * a
    return o


P = {}


def place(f):
    P[f.__name__] = f
    return f


GREEN = ["#1f3d17", "#386226", "#5d8a34", "#8fb552", "#c3d67a"]


@place
def meadow():
    seed(5)
    im = sky(["#3f8fd0", "#7fbbe6", "#cfe6ee"], 1.0, scale=520, th=0.50)
    im = ridge(im, prof(HZ - 62, 34, 520), ["#7f9fb0", "#9db8bd", "#b8cdc8"], 90, 0.4)
    im = ridge(im, prof(HZ - 26, 26, 380), ["#5f8a68", "#7fa576", "#a5bf86"], 70, 0.5)
    im = field(im, HZ - 6, ["#5d8a2f", "#7fa93f", "#9dbd52", "#7ba23a"])
    L = Leaves(im)
    for i in range(46):
        L.puff(R(0, W), HZ - 8 - R(0, 10), R(24, 60), R(14, 30), ["#23431f", "#3c6a30", "#5f8f41", "#8db65c"], 70, 5)
    for x, h in ((330, 250), (628, 330), (700, 190), (918, 240), (1230, 330), (1420, 190), (70, 210)):
        L.tree(x, HZ + 16, h, GREEN, size=h * 0.026)
    im = lens(L.out(), 5, 0.25)
    return bokeh(im, 40, HZ - 70, HZ + 30, "#fbffd8", 9, 0.22)


@place
def farm():
    seed(15)
    im = sky(["#5aa3da", "#9ccbea", "#f3ead0"], 0.9, "#fffaf0", "#c9c6c8", scale=480, th=0.53)
    im = ridge(im, prof(HZ - 40, 30, 460), ["#7c9d86", "#97b28c", "#b9caa0"], 80, 0.4)
    im = field(im, HZ - 6, ["#7d8f3a", "#a0a64a", "#bdb762", "#8fa242"])
    L = Leaves(im)
    for i in range(34):
        L.puff(R(0, W), HZ - 6 - R(0, 8), R(22, 54), R(12, 26), ["#2d4a21", "#4a7331", "#739846", "#a5bd66"], 60, 5)
    for x, h in ((520, 250), (640, 190), (985, 300), (1340, 260), (150, 240)):
        L.tree(x, HZ + 14, h, GREEN, size=h * 0.026)
    im = L.out().copy()
    q = (im * 255).astype(np.uint8).copy()
    bx, by = 745, HZ + 18

    def poly(p, c):
        cv2.fillPoly(q, [np.array([(bx + a, by + b) for a, b in p], np.int32)], BGR(C(c)), cv2.LINE_AA)

    poly([(-20, 0), (-20, -112), (150, -112), (150, 0)], "#8e2f23")
    poly([(-92, 0), (-92, -108), (-56, -160), (-20, -108), (-20, 0)], "#a93b2b")
    poly([(-20, -112), (-56, -164), (118, -164), (158, -112)], "#6f6a68")
    poly([(-98, -104), (-56, -168), (-14, -104), (-20, -102), (-56, -156), (-92, -102)], "#f0e8da")
    poly([(-76, 0), (-76, -62), (-36, -62), (-36, 0)], "#f0e8da")
    poly([(-72, 0), (-72, -58), (-40, -58), (-40, 0)], "#6e241b")
    for k in range(8):
        poly([(-10 + k * 20, 0), (-10 + k * 20, -110), (-9 + k * 20, -110), (-9 + k * 20, 0)], "#75261c")
    poly([(20, -40), (20, -78), (48, -78), (48, -40)], "#f0e8da")
    poly([(24, -44), (24, -74), (44, -74), (44, -44)], "#3b4a55")
    poly([(90, -40), (90, -78), (118, -78), (118, -40)], "#f0e8da")
    poly([(94, -44), (94, -74), (114, -74), (114, -44)], "#3b4a55")
    L = Leaves(q / 255.0)
    [L.puff(R(bx - 130, bx + 190), by - 2, R(14, 30), R(6, 12), ["#3d5c26", "#6b8a38", "#a1b154"], 40, 4) for _ in range(9)]
    return bokeh(lens(L.out(), 4.5, 0.2), 30, HZ - 60, HZ + 30, "#fff3c4", 9, 0.2)


@place
def savanna():
    seed(21)
    im = sky(["#e2a35c", "#f2c27c", "#fbe3b0"], 0.7, "#fff0cf", "#e0a873", scale=600, th=0.53)
    im = glow(im, 560, 430, 520, "#fff0c4", 1.0)
    im = glow(im, 560, 430, 70, "#ffffff", 0.9)
    im = ridge(im, prof(HZ - 70, 60, 620), ["#c29a78", "#d3ad87", "#e2c199"], 90, 0.35)
    im = ridge(im, prof(HZ - 20, 22, 420), ["#a88752", "#bd9c60", "#cfb174"], 60, 0.4)
    im = field(im, HZ - 4, ["#a27c3a", "#c49c50", "#d9b768", "#b98f46"])
    L = Leaves(im)
    for i in range(60):
        L.puff(R(0, W), HZ - R(0, 8), R(12, 34), R(7, 15), ["#4d4a22", "#736d30", "#98903f", "#bdb35c"], 30, 4)
    for x, h in ((668, 330), (905, 190), (790, 100), (1190, 290), (300, 300), (60, 190), (1440, 170), (480, 120)):
        L.acacia(x, HZ + 10, h, ["#3a3d17", "#5f5f24", "#8a8433", "#b9aa50"])
    im = glow(L.out(), 560, 430, 640, "#ffdf9c", 0.32)
    return bokeh(lens(im, 4.5, 0.3), 30, HZ - 60, HZ + 40, "#fff0c0", 10, 0.2)


@place
def beach():
    seed(33)
    im = sky(["#2f8fd0", "#74bfe6", "#d6eef0"], 0.95, scale=460, th=0.53)
    im = ridge(im, prof(HZ - 30, 24, 520), ["#7aa6ac", "#92b9b4", "#a9c9bd"], 70, 0.4)
    a = np.clip(Y - (HZ - 14), 0, 1)
    v = np.clip((Y - HZ + 14) / 110, 0, 1)
    sea = ramp(v, ["#1d7fae", "#2a9fbd", "#54c3c4", "#aee6da"])
    d = np.maximum(Y - HZ + 20, 1)
    n = fbm(W, H, 300, 7, 5)
    w = sm(0.60, 0.74, n + 0.0 * v)
    sea = sea + w[..., None] * 0.42 * (1 - 0.3 * v[..., None])
    im = mix(im, sea, a)
    for y, t in ((HZ + 44, 5), (HZ + 70, 8), (HZ + 96, 13)):
        q = y + (fbm(W, 1, 220, 1, 4)[0] - 0.5) * 18
        f = np.exp(-(((Y - q[None]) / t) ** 2)) * (0.55 + 0.6 * fbm(W, H, 60, 20, 4))
        im = mix(im, C("#ffffff"), np.clip(f * 1.1, 0, 1))
    sh = prof(HZ + 106, 8, 300)
    im = mix(im, ramp(np.clip((Y - sh[None]) / 200, 0, 1), ["#c9a877", "#ecd4a2", "#f0dbb0"]), sm(0, 10, Y - sh[None]))
    L = Leaves(im)
    L.palm(560, HZ + 118, 460, 0.55, ["#2f6b33", "#4b8f3c", "#7db651", "#a7cf69"])
    L.palm(985, HZ + 112, 380, -0.6, ["#2f6b33", "#4b8f3c", "#7db651", "#a7cf69"])
    L.palm(120, HZ + 118, 400, 0.3, ["#2f6b33", "#4b8f3c", "#7db651"])
    return bokeh(lens(L.out(), 4.5, 0.5), 90, HZ - 8, HZ + 70, "#ffffff", 7, 0.3)


@place
def room():
    seed(47)
    im = ramp(np.clip(Y / 760, 0, 1), ["#e6b48a", "#e9bb93", "#d9a27a"])
    q = (im * 255).astype(np.uint8).copy()

    def box(x, y, w, h, c):
        cv2.rectangle(q, (int(x), int(y)), (int(x + w), int(y + h)), BGR(C(c)), -1, cv2.LINE_AA)

    box(420, 60, 330, 430, "#fbf1dd")
    g = sky(["#8fc7ea", "#cfe8ef", "#eef4e4"], 0.8, scale=300)
    G = Leaves(g)
    [G.puff(R(420, 760), R(340, 470), R(40, 80), R(30, 60), GREEN, 120, 7) for _ in range(9)]
    g = (G.out() * 255).astype(np.uint8)
    q[82:470, 442:728] = g[82:470, 442:728]
    box(578, 60, 14, 430, "#fbf1dd")
    box(420, 262, 330, 12, "#fbf1dd")
    box(398, 486, 374, 22, "#fff7e6")
    for x0, x1 in ((330, 452), (720, 842)):
        for x in range(x0, x1):
            k = 0.5 + 0.5 * np.sin(x * 0.16 + np.sin(x * 0.05) * 2)
            cv2.line(q, (x, 36), (x, 560), BGR((C("#b9573f") * (1 - k) + C("#ec9b79") * k)), 1)
    box(300, 28, 570, 12, "#7d4a2c")
    for y in (210, 350, 490):
        box(880, y, 330, 12, "#8a5636")
    box(872, 90, 14, 460, "#7b4a2d")
    box(1206, 90, 14, 460, "#7b4a2d")
    cols = ["#2f6f7c", "#e2b04a", "#c4503c", "#efe0c2", "#5b8a5e", "#34526e", "#d98a5a"]
    for y in (210, 350, 490):
        x = 890
        while x < 1190:
            w = R(12, 30)
            h = R(74, 112)
            if R(0, 1) < 0.86:
                box(x, y - h, w - 2, h, cols[int(R(0, 7))])
            x += w
    L = Leaves(q / 255.0)
    L.puff(1105, 128, 56, 50, ["#28552f", "#47813f", "#7fb05b"], 160, 9)
    q = (L.out() * 255).astype(np.uint8).copy()
    cv2.rectangle(q, (1072, 162), (1138, 210), BGR(C("#cf7a55")), -1)
    box(60, 300, 190, 320, "#7f5134")
    cv2.circle(q, (150, 220), 70, BGR(C("#fbe3b0")), -1, cv2.LINE_AA)
    box(0, HZ - 44, W, 30, "#f6e7cf")
    im = q / 255.0
    im = im.astype(np.float32)
    fl = np.clip((Y - HZ + 14), 0, 1)
    im = mix(im, ramp(np.clip((Y - HZ) / 400, 0, 1), ["#a56a41", "#b77a4a"]), fl)
    im = glow(im, 590, 270, 520, "#ffe9bd", 0.42)
    im = glow(im, 150, 220, 240, "#ffd58e", 0.55)
    im *= (1 - 0.10 * sm(500, 900, np.abs(X - W / 2)))[..., None]
    return bokeh(lens(im, 8, 0.45), 12, 80, 460, "#ffe7b5", 15, 0.25)


def trunks(L, n, y, cols, w=(10, 34), h=640, lean=18):
    for i in range(n):
        x = R(0, W)
        ww = R(*w)
        k = int(R(0, len(cols)))
        L.limb([(x, y + R(-6, 24)), (x + R(-lean, lean), y - h * 0.5), (x + R(-lean, lean) * 2, y - h)], ww, ww * 0.7, *cols[k])


@place
def autumn():
    seed(61)
    im = ramp(np.clip(Y / HZ, 0, 1), ["#f0c77e", "#f7dca0", "#fdf0c8"])
    im = glow(im, 720, 250, 520, "#fff6d6", 0.9)
    L = Leaves(im)
    for _ in range(90):
        L.puff(R(0, W), R(0, HZ - 60), R(40, 90), R(26, 60), ["#c98a3c", "#e0a950", "#f0c878", "#f9e2a8"], 50, 10)
    trunks(L, 26, HZ - 4, [("#b99a72", "#d8bf98"), ("#a8875e", "#cfb48c")], (6, 14))
    im = L.out() * 0.55 + C("#f9e3ae") * 0.45
    im = ridge(im, prof(HZ - 14, 14, 300), ["#b5803c", "#d09a4c", "#e3b768"], 50, 0.5)
    L = Leaves(im)
    for _ in range(46):
        L.puff(R(0, W), R(-20, 330), R(60, 120), R(34, 70), ["#7a3412", "#b4531a", "#dd7d22", "#f2a93c", "#f9d277"], 90, 11)
    trunks(L, 9, HZ + 34, [("#3f2f24", "#7a6048"), ("#d9d2c4", "#f5f0e4"), ("#4c382a", "#8b6d50")], (20, 46))
    [L.puff(R(0, W), HZ + R(0, 26), R(30, 70), R(12, 26), ["#6a3a16", "#a65a1e", "#d98a30", "#e9b558"], 60, 7) for _ in range(26)]
    im = rays(L.out(), 720, -120, "#fff0c0", 0.30, 14, 1.4, 900)
    im = field(im, HZ + 26, ["#8a5324", "#b06f2c", "#cf9340", "#99602a"])
    return bokeh(lens(im, 5.5, 0.4), 60, 60, HZ, "#fff2c0", 16, 0.26)


@place
def jungle():
    seed(71)
    im = ramp(np.clip(Y / HZ, 0, 1), ["#7fae72", "#b4cf94", "#dbe8b8"])
    im = glow(im, 760, 240, 420, "#fbffdc", 0.8)
    L = Leaves(im)
    for _ in range(80):
        L.puff(R(0, W), R(-10, HZ - 20), R(50, 100), R(34, 70), ["#4f8250", "#6f9f5e", "#97bd76", "#c2d995"], 50, 11)
    trunks(L, 16, HZ, [("#5d7a58", "#86a278"), ("#6d8a62", "#9ab888")], (8, 20))
    im = L.out() * 0.62 + C("#cfe3a8") * 0.38
    L = Leaves(im)
    for _ in range(60):
        x = R(0, W)
        L.puff(
            x,
            R(-20, 300) if abs(x - W / 2) < 240 else R(-20, HZ - 60),
            R(60, 120),
            R(40, 80),
            ["#12331c", "#1f5228", "#3b7a34", "#6ea548", "#a9cd68"],
            80,
            12,
        )
    trunks(L, 7, HZ + 30, [("#2f2a1e", "#5f5a3e"), ("#3d3324", "#74684a")], (24, 58))
    for _ in range(12):
        x = R(0, W)
        L.limb([(x, -10), (x + R(-60, 60), R(120, 260)), (x + R(-90, 90), R(160, 460))], 4, 3, "#2c4222", "#56743a")
    for _ in range(70):
        x, y = R(0, W), HZ + R(-46, 40)
        for k in range(9):
            a = R(-2.7, -0.45)
            r = R(30, 80)
            L.limb(
                [(x, y), (x + np.cos(a) * r * 0.6, y + np.sin(a) * r * 0.8), (x + np.cos(a) * r, y + np.sin(a) * r * 0.6)],
                7,
                2,
                ["#1d4a26", "#2f6b30", "#4f8f3c"][int(R(0, 3))],
                "#86b556",
            )
    im = rays(L.out(), 760, -160, "#f4ffd0", 0.26, 14, 1.3, 800)
    im = field(im, HZ + 34, ["#2f4a22", "#4b6b2c", "#6c8436", "#3d5826"])
    return bokeh(lens(im, 5.5, 0.4), 46, 40, HZ - 20, "#f2ffc8", 17, 0.26)


@place
def bamboo():
    seed(81)
    im = ramp(np.clip(Y / HZ, 0, 1), ["#9cc08a", "#c4d9a8", "#e6efd0"])
    im = glow(im, 740, 260, 460, "#fdffe8", 0.8)
    L = Leaves(im)

    def cane(x, w, c, c2, node):
        t = R(-26, 26)
        L.limb([(x, HZ + R(0, 40)), (x + t * 0.4, 300), (x + t, -20)], w, w * 0.8, c, c2)
        y = HZ
        while y > 0:
            q = (HZ - y) / HZ
            xx = x + t * (q * q * 0.2 + q * 0.8)
            cv2.line(
                L.im, (int(xx - w * 0.55), int(y)), (int(xx + w * 0.55), int(y)), BGR(C(node)), max(2, int(w * 0.16)), cv2.LINE_AA
            )
            y -= R(62, 96)

    for _ in range(70):
        cane(R(0, W), R(6, 12), "#9dbb82", "#c4d8a4", "#86a570")
    im = L.out() * 0.6 + C("#dbe8c0") * 0.4
    L = Leaves(im)
    for _ in range(34):
        cane(R(0, W), R(12, 20), "#5f8c42", "#9cc062", "#4a7034")
    for _ in range(50):
        L.puff(R(0, W), R(-20, 320), R(50, 100), R(30, 60), ["#2d5a28", "#4f8436", "#7fae4a", "#b5d472"], 70, 9)
    for _ in range(9):
        cane(R(0, W), R(24, 34), "#4d7a34", "#a3c866", "#365c28")
    [L.puff(R(0, W), HZ + R(4, 30), R(30, 80), R(12, 30), ["#274a20", "#44722e", "#74983f", "#a5c25e"], 70, 7) for _ in range(30)]
    im = rays(L.out(), 740, -140, "#fbffe0", 0.24, 12, 1.2, 800)
    im = field(im, HZ + 30, ["#4c6a2c", "#6c8a38", "#8ea54a", "#587630"])
    return bokeh(lens(im, 5.5, 0.35), 40, 60, HZ - 40, "#fbffdc", 16, 0.24)


@place
def peaks_():
    seed(91)
    im = sky(["#2f6fb4", "#6ea6d8", "#cfe2ef"], 0.75, "#ffffff", "#b4c4da", scale=500, th=0.54)
    im = peaks(im, HZ - 250, 170, 560, ["#6d7fa0", "#93a5c0", "#b4c2d4"], ["#a9bddb", "#dfe9f5", "#ffffff"], "#b9cfe6", 0.50)
    im = peaks(im, HZ - 130, 150, 430, ["#3d4558", "#6b7386", "#99a0ac"], ["#8fa8cd", "#d3e0f0", "#ffffff"], "#aec4de", 0.22)
    im = ridge(im, prof(HZ - 16, 40, 360, 7), ["#8ba3c6", "#c8d7ea", "#f4f8fd"], 90, 0.8, 1.0)
    L = Leaves(im)
    for _ in range(22):
        x = R(0, W)
        [
            L.dab(x + R(-30, 30), HZ + R(-4, 22), R(8, 26), C(["#4a4f5c", "#6c7280", "#8d92a0"][int(R(0, 3))]), R(-20, 20), 0.6)
            for _ in range(6)
        ]
    im = field(L.out(), HZ + 18, ["#b9cbe2", "#dbe6f2", "#f6fafe", "#d3e0ef"], 0.8)
    return bokeh(lens(im, 4, 0.25), 40, 60, HZ, "#ffffff", 6, 0.35)


@place
def wetland():
    seed(101)
    im = sky(["#7fb0c8", "#bcd6d4", "#f6e8c8"], 0.7, "#fff8ea", "#c4c4bc", scale=560, th=0.53)
    im = glow(im, 860, 470, 420, "#fff2cc", 0.6)
    im = ridge(im, prof(HZ - 52, 30, 520), ["#8fa79a", "#a6baa4", "#bfccac"], 80, 0.35)
    L = Leaves(im)
    for _ in range(50):
        L.puff(R(0, W), HZ - 40 - R(0, 14), R(26, 64), R(16, 36), ["#4c6844", "#6c8652", "#93a566", "#bcc684"], 50, 6)
    for x, h in ((410, 190), (1180, 230), (1400, 150), (650, 230), (890, 150)):
        L.tree(x, HZ - 22, h, ["#4c6844", "#6c8652", "#93a566", "#bcc684"], size=h * 0.03)
    im = L.out()
    up = im[: HZ - 22][::-1]
    k = HZ - 22
    n = min(H - k, up.shape[0])
    w = im.copy()
    w[k : k + n] = up[:n] * 0.80 + C("#a9c0b4") * 0.16
    sh = (fbm(W, H, 260, 5, 5) - 0.5) * 26
    w = cv2.remap(
        w.astype(np.float32),
        (X + sh).astype(np.float32),
        (Y + sh * 0.5).astype(np.float32),
        cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_REFLECT,
    )
    im = mix(im, w, np.clip(Y - k, 0, 1))
    im = im + (sm(0.60, 0.72, fbm(W, H, 300, 5, 4)) * np.clip(Y - k, 0, 1) * 0.22)[..., None]
    L = Leaves(im)
    for _ in range(520):
        x = R(0, W)
        y = HZ + R(24, 62)
        hh = R(60, 170) * (0.45 if abs(x - W / 2) < 170 else 1)
        b = R(-26, 26)
        L.limb(
            [(x, y), (x + b * 0.3, y - hh * 0.6), (x + b, y - hh)],
            4,
            1.5,
            ["#5a6a2c", "#7f8a3c", "#a8a455", "#c9bd70"][int(R(0, 4))],
        )
    im = field(L.out(), HZ + 62, ["#76693c", "#93844c", "#b3a262", "#85783f"])
    return bokeh(lens(im, 5, 0.35), 40, HZ - 30, HZ + 50, "#fff6d8", 9, 0.25)


@place
def ice():
    seed(111)
    im = sky(["#4f97cc", "#9ecbe4", "#eef4f2"], 0.8, "#ffffff", "#bfd0e0", scale=600, th=0.53)
    im = peaks(im, HZ - 60, 64, 420, ["#8aa6c4", "#a9c0d8", "#c3d5e6"], ["#b4cae4", "#e4eef8", "#ffffff"], "#cfe0ee", 0.45)
    a = np.clip(Y - (HZ - 22), 0, 1)
    sea = ramp(np.clip((Y - HZ + 22) / 80, 0, 1), ["#2d6f98", "#3f8fb0", "#6cb4c6"])
    sea = sea + (sm(0.60, 0.74, fbm(W, H, 240, 6, 5)) * 0.34)[..., None]
    im = mix(im, sea, a)
    q = (np.clip(im, 0, 1) * 255).astype(np.uint8).copy()
    for x, w, h in ((300, 250, 150), (850, 190, 130), (1240, 330, 210), (640, 130, 70), (60, 160, 110)):
        pts = (
            [(x - w / 2, HZ - 4)]
            + [
                (
                    x - w / 2 + w * (i + 0.5) / 9 + R(-6, 6),
                    HZ - 4 - h * (0.35 + 0.65 * np.sin(np.pi * (i + 0.7) / 9.6)) * R(0.72, 1.1),
                )
                for i in range(9)
            ]
            + [(x + w / 2, HZ - 4)]
        )
        cv2.fillPoly(q, [np.array(pts, np.int32)], BGR(C("#dcebf6")), cv2.LINE_AA)
        for i in range(1, 9):
            a0, a1 = pts[i], pts[i + 1]
            cv2.fillPoly(
                q,
                [np.array([a0, a1, ((a0[0] + a1[0]) / 2 + R(-14, 20), HZ - 4), (a0[0] + R(-8, 8), HZ - 4)], np.int32)],
                BGR(C(["#b9d5ec", "#f8fcff", "#9cc2e0", "#e6f1fa", "#cbe0f0"][int(R(0, 5))])),
                cv2.LINE_AA,
            )
    im = field(q.astype(np.float32) / 255, HZ + 34, ["#c3d8ea", "#e0ecf5", "#f8fbfe", "#d8e6f2"], 0.8)
    return bokeh(lens(im, 4, 0.3), 60, HZ - 20, HZ + 34, "#ffffff", 6, 0.35)


def sea(cols, ray="#dff8ff", k=0.30, x=760):
    im = ramp(np.clip(Y / H, 0, 1), cols)
    im = glow(im, x, -90, 560, "#eaffff", 0.75)
    n = fbm(W, H, 260, 60, 5)
    s = sm(0.52, 0.70, n) * sm(230, 0, Y)
    im = im + s[..., None] * 0.42
    im = rays(im, x, -420, ray, k, 26, 1.5, 1100)
    return rays(im, x - 60, -420, ray, k * 0.6, 18, 1.3, 1300)


@place
def reef():
    seed(121)
    im = sea(["#8fe4ea", "#3fbcd2", "#2292ba", "#1a78a4", "#17668f"])
    for y, h, c, hz in (
        (HZ - 30, 130, ["#2a86a8", "#3594b4", "#46a5c0"], 0.55),
        (HZ + 10, 90, ["#256f8c", "#3c88a0", "#5aa3b2"], 0.3),
    ):
        L = Leaves(im)
        for _ in range(60):
            x = R(0, W)
            d = 0.35 + 0.65 * sm(140, 460, abs(x - W / 2))
            if R(0, 1) < 0.55:
                L.puff(x, y - R(0, h * 0.5) * d, R(30, 80) * d + 16, R(20, 54) * d + 10, c, 50, 9)
            else:
                for k in range(8):
                    a = R(-2.3, -0.8)
                    r = R(40, h) * d
                    L.limb(
                        [
                            (x, y),
                            (x + np.cos(a) * r * 0.5, y + np.sin(a) * r * 0.7),
                            (x + np.cos(a) * r * 0.7 + R(-10, 10), y + np.sin(a) * r),
                        ],
                        9,
                        4,
                        c[int(R(0, 3))],
                    )
        im = L.out()
    q = (im * 255).astype(np.uint8).copy()
    for cx, cy, n in ((560, 250, 34), (960, 330, 22)):
        for _ in range(n):
            x, y = cx + R(-130, 130), cy + R(-50, 50)
            s = R(5, 9)
            c = BGR(C(["#bfe9ee", "#8fd2de", "#f2d98a"][int(R(0, 3))]))
            cv2.ellipse(q, (int(x), int(y)), (int(s * 1.5), int(s * 0.6)), R(-8, 8), 0, 360, c, -1, cv2.LINE_AA)
            cv2.fillPoly(
                q,
                [np.array([(x + s * 1.2, y), (x + s * 2.2, y - s * 0.6), (x + s * 2.2, y + s * 0.6)], np.int32)],
                c,
                cv2.LINE_AA,
            )
    im = q.astype(np.float32) / 255
    im = mix(im, ramp(np.clip((Y - HZ) / 300, 0, 1), ["#3d9db4", "#7fc0c0"]), sm(HZ - 6, HZ + 30, Y))
    return lens(rays(im, 760, -420, "#eaffff", 0.12, 14, 1.3, 1300), 4.5, 0.3)


@place
def ocean():
    seed(131)
    im = sea(["#7fd6ee", "#2f9fd0", "#1870ac", "#0f4f88", "#0a3664", "#072648"], k=0.34)
    q = (np.clip(im, 0, 1) * 255).astype(np.uint8).copy()
    for _ in range(70):
        x, y = R(480, 1080) + R(-160, 160), R(300, 520)
        s = R(3, 6)
        cv2.ellipse(
            q,
            (int(x), int(y)),
            (int(s * 1.6), int(s * 0.5)),
            R(-14, 4),
            0,
            360,
            BGR(C(["#6fbfe0", "#4fa4cc"][int(R(0, 2))])),
            -1,
            cv2.LINE_AA,
        )
    return lens(q.astype(np.float32) / 255, 4, 0.2)


@place
def lake():
    seed(141)
    im = sea(["#d5e6a8", "#8fbf8a", "#4e9384", "#2f7272", "#255c5e"], "#f6ffd0", 0.28)
    for hz, c, n, wd in (
        (0.55, ["#4d8f78", "#5f9f80", "#7db48c"], 60, 6),
        (0.15, ["#1f5c44", "#2f7a4c", "#5a9c58", "#8fbf68"], 44, 10),
    ):
        L = Leaves(im)
        for _ in range(n):
            x = R(0, W)
            d = 0.4 + 0.6 * sm(120, 420, abs(x - W / 2))
            h = R(160, 430) * d
            b = R(-50, 50)
            B = L.limb([(x, HZ + 40), (x + b, HZ - h * 0.5), (x - b * 0.6, HZ - h)], wd * 0.6, 2, c[0], c[1])
            for j in range(4, 40, 2):
                [
                    L.dab(
                        B[j][0] + sd * wd * 1.6,
                        B[j][1] - 4,
                        wd * 1.7 * (1 - 0.4 * j / 40),
                        C(c[int(R(0, len(c)))]),
                        -sd * 40 + R(-12, 12),
                        0.34,
                    )
                    for sd in (-1, 1)
                ]
        im = L.out() * (1 - hz * 0.5) + C("#6fae90") * hz * 0.5
    im = mix(im, ramp(np.clip((Y - HZ) / 300, 0, 1), ["#4f8a74", "#7a9b78"]), sm(HZ - 6, HZ + 40, Y))
    return lens(rays(im, 760, -420, "#f8ffd8", 0.14, 14, 1.3, 1300), 5.5, 0.35)


# ---------- grounds, 512 px, tiling ----------
S = 512


def tf(n, oct=5, gain=0.55, ny=None):
    out = np.zeros((S, S), np.float32)
    a = 1
    t = 0
    for o in range(oct):
        gx, gy = n * 2**o, (ny or n) * 2**o
        if gx > S:
            break
        g = rng.random((min(gy, S), gx)).astype(np.float32)
        g = np.pad(g, 2, mode="wrap")
        m = cv2.resize(g, None, fx=S / gx, fy=S / min(gy, S), interpolation=cv2.INTER_CUBIC)
        px, py = int(2 * S / gx), int(2 * S / min(gy, S))
        out += a * m[py : py + S, px : px + S]
        t += a
        a *= gain
    out /= t
    return (out - out.min()) / (out.max() - out.min())


def wb(a, s):
    p = 16
    return cv2.GaussianBlur(np.pad(a.astype(np.float32), p, mode="wrap"), (0, 0), s)[p:-p, p:-p]


def relief(h, k=3):
    return np.clip(1 + (np.roll(h, 1, 1) - np.roll(h, -1, 1) + np.roll(h, 1, 0) - np.roll(h, -1, 0)) * k, 0.4, 1.6)[..., None]


class T(Leaves):
    def dab(s, x, y, r, c, ang=0, q=0.6):
        for dx in (-S, 0, S):
            for dy in (-S, 0, S):
                if -r * 2 < x + dx < S + r * 2 and -r * 2 < y + dy < S + r * 2:
                    cv2.ellipse(
                        s.im,
                        (int((x + dx) * 8), int((y + dy) * 8)),
                        (max(4, int(r * 8)), max(3, int(r * q * 8))),
                        ang,
                        0,
                        360,
                        tuple(float(v) * 255 for v in np.clip(c, 0, 1)),
                        -1,
                        cv2.LINE_AA,
                        3,
                    )


def leaf(t, x, y, r, cols):
    c = C(cols[int(R(0, len(cols)))]) * R(0.8, 1.15)
    a = R(0, 180)
    t.dab(x + 2, y + 3, r, C("#1d140c") * 1.0, a, 0.45)
    t.dab(x, y, r, c, a, 0.45)
    t.dab(x, y, r * 0.96, c * 0.72, a, 0.05)


def stone(t, x, y, r, cols):
    c = C(cols[int(R(0, len(cols)))]) * R(0.8, 1.1)
    a = R(0, 180)
    q = R(0.6, 0.9)
    t.dab(x + r * 0.18, y + r * 0.24, r * 1.04, c * 0.35, a, q)
    t.dab(x, y, r, c * 0.82, a, q)
    t.dab(x - r * 0.12, y - r * 0.14, r * 0.72, c, a, q)
    t.dab(x - r * 0.24, y - r * 0.28, r * 0.3, c * 1.18, a, q)


G = {}


def ground(f):
    G[f.__name__] = f
    return f


@ground
def grass():
    seed(201)
    h = tf(6)
    d = tf(64, 3)
    im = ramp(h * 0.6 + d * 0.4, ["#33501c", "#4c7326", "#6d9534", "#8fb24a"])
    return im * relief(d, 1.2)


@ground
def dirt():
    seed(202)
    h = tf(5)
    d = tf(48, 4)
    im = ramp(h * 0.55 + d * 0.45, ["#7f5b33", "#a27a48", "#c39c64", "#d9b981"]) * relief(tf(24, 5), 1.6)
    t = T(im)
    [stone(t, R(0, S), R(0, S), R(1.5, 5), ["#a58a66", "#c7ab82", "#8a6f50"]) for _ in range(150)]
    return t.out()


@ground
def sand():
    seed(203)
    yy, xx = np.mgrid[0:S, 0:S] / S
    w = tf(4, 4)
    r = 0.5 + 0.5 * np.sin((yy * 13 + (w - 0.5) * 1.5 + 0.10 * np.sin(xx * 6.283 * 2)) * 6.283)
    r = np.roll(r, 0)
    g = rng.random((S, S)).astype(np.float32)
    im = ramp(0.35 + 0.35 * r * 0.6 + 0.3 * w, ["#cfae78", "#e6ca96", "#f3dfb4"])
    return im * relief(wb(r, 2), 1.4) * (1 + (g[..., None] - 0.5) * 0.16)


@ground
def wood():
    seed(204)
    im = np.zeros((S, S, 3), np.float32)
    cols = ["#b87b4c", "#ad7142", "#c08555", "#a86c3f", "#b67849"]
    for i in range(8):
        n = tf(28, 4, 0.6, 2)[:, :64]
        c = C(cols[(i * 3) % 5])
        im[:, i * 64 : i * 64 + 64] = c * (1 + (n[..., None] - 0.5) * 0.42)
        im[:, i * 64 : i * 64 + 2] *= 0.45
        j = int((i * 197) % S)
        im[j : j + 2, i * 64 : i * 64 + 64] *= 0.5
    return im


@ground
def leaves():
    seed(205)
    im = ramp(tf(8), ["#4a2f18", "#6b4522", "#8d5c2a"]) * relief(tf(30), 1.5)
    t = T(im)
    [leaf(t, R(0, S), R(0, S), R(7, 15), ["#b4531a", "#dd7d22", "#f2a93c", "#8f3d14", "#c98a3c", "#e9c060"]) for _ in range(620)]
    return t.out()


@ground
def forest():
    seed(206)
    h = tf(5)
    im = ramp(h * 0.6 + tf(48, 3) * 0.4, ["#2a2415", "#46401f", "#5d6428", "#76823a"]) * relief(tf(28), 1.5)
    t = T(im)
    [leaf(t, R(0, S), R(0, S), R(5, 12), ["#6b5128", "#8a6b34", "#5d6a2c", "#4a5a26", "#a38646", "#7d8a3a"]) for _ in range(330)]
    return t.out()


@ground
def snow():
    seed(207)
    h = tf(3, 5, 0.5)
    g = rng.random((S, S)).astype(np.float32)
    im = ramp(0.25 + h * 0.7, ["#a9c1de", "#d2e0f0", "#f3f8fd", "#ffffff"]) * relief(wb(h, 2), 3.2)
    return im * (1 + (g[..., None] - 0.6) * 0.05)


@ground
def ice_():
    seed(208)
    h = tf(3, 5)
    im = ramp(0.15 + h * 0.8, ["#93bcdc", "#bfdaec", "#e3eff8", "#fafdff"])
    t = T(im)
    for _ in range(14):
        x, y, a = R(0, S), R(0, S), R(0, 6.28)
        for _ in range(60):
            x += np.cos(a) * 5
            y += np.sin(a) * 5
            a += R(-0.3, 0.3)
            t.dab(x % S, y % S, 1.6, C("#ffffff"), 0, 1)
            t.dab((x + 2) % S, (y + 2) % S, 1.2, C("#8fb6d6"), 0, 1)
    return cv2.GaussianBlur(t.out(), (0, 0), 0.7) * relief(h, 1.5)


@ground
def mud():
    seed(209)
    h = tf(5)
    im = ramp(h * 0.6 + tf(30, 4) * 0.4, ["#54422a", "#75603c", "#96804f", "#b39c67"]) * relief(tf(14, 5), 2.2)
    t = T(im)
    [stone(t, R(0, S), R(0, S), R(2, 7), ["#8c7a5a", "#a8967a", "#6e6048"]) for _ in range(70)]
    return t.out()


@ground
def seabed():
    seed(210)
    yy, xx = np.mgrid[0:S, 0:S] / S
    w = tf(4, 4)
    r = (0.5 + 0.5 * np.sin((yy * 11 + (w - 0.5) * 2.2) * 6.283)).astype(np.float32)
    im = ramp(0.3 + 0.3 * r + 0.35 * w, ["#b9ac86", "#d8cba2", "#efe5c4"])
    im = im * relief(wb(r, 3), 2.2)
    t = T(im)
    [stone(t, R(0, S), R(0, S), R(1.5, 5), ["#e9dcc6", "#c9a08c", "#d8c4b4", "#9a8f80"]) for _ in range(110)]
    return t.out()


@ground
def gravel():
    seed(211)
    t = T(ramp(tf(8), ["#3a4030", "#565a40"]))
    [
        stone(t, R(0, S), R(0, S), R(6, 20) ** 1.0, ["#8d8a6c", "#a59c78", "#6f755c", "#b5a988", "#77705a", "#939c82"])
        for _ in range(1100)
    ]
    return t.out()


def save(name, im, q):
    cv2.imwrite(os.path.join(OUT, name + ".jpg"), (im[..., ::-1] * 255 + 0.5).astype(np.uint8), [1, q])
    print(name, flush=True)


def main():
    global OUT
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("names", nargs="*")
    p.add_argument("--out", default=OUT)
    a = p.parse_args()
    OUT = a.out
    os.makedirs(OUT, exist_ok=True)
    for n, f in P.items():
        k = n.strip("_")
        if a.names and k not in a.names:
            continue
        im = grade(f())
        im = np.clip(im + rng.normal(0, 0.004, im.shape), 0, 1).astype(np.float32)
        save(k, cv2.resize(im, (1216, 832), interpolation=cv2.INTER_AREA), 86)
    for n, f in G.items():
        k = "g_" + n.strip("_")
        if a.names and k not in a.names:
            continue
        save(k, np.clip(f(), 0, 1).astype(np.float32), 84)


if __name__ == "__main__":
    main()

"""Whales, fish, ray, turtle, octopus, and the two birds."""

from kit import *


def loft(A, g, P, k=0.05, tag=""):
    """body of revolution: P = (z, y, half width, half height, bone), front to back"""
    from scipy.interpolate import PchipInterpolator as PI

    z = np.array([p[0] for p in P])[::-1]
    f = PI(z, np.array([p[1:4] for p in P])[::-1])
    zz = np.linspace(P[0][0], P[-1][0], 26)
    Q = []
    for q in zz:
        i = min(len(P) - 2, max(0, int(np.searchsorted(-np.array([p[0] for p in P]), -q)) - 1))
        Q.append((q, *f(q), P[i][4]))
    P = Q
    k = min(k, 0.028)
    for a, b in zip(P[:-1], P[1:]):
        r = (a[3] + b[3]) / 2
        s = ((a[2] + b[2]) / 2) / r
        A.rc(g, a[4], (0, a[1], a[0]), (0, b[1], b[0]), a[3], b[3], k, sq=(s, 1, 1), bone2=b[4], tag=tag)


def fin(A, g, bones, pts, rad, th=0.16, k=0.02, axis=1, mirror=True, tag="fin"):
    """a blade: a chain of flattened tapering rods"""
    sq = [1, 1, 1]
    sq[axis] = th
    for i in range(len(pts) - 1):
        A.rc(
            g,
            bones[min(i, len(bones) - 1)],
            pts[i],
            pts[i + 1],
            rad[i],
            rad[i + 1],
            k,
            sq=sq,
            mirror=mirror,
            bone2=bones[min(i + 1, len(bones) - 1)],
            tag=tag,
        )


def swimmer(name, chain, head, **look):
    A = Beast(name, fam="swim", **look)
    A.bone("pelvis", "", (0, 0, 0))
    A.bone("chest", "pelvis", (0, 0, chain[0]))
    A.bone("head", "chest", (0, head[0], head[1]))
    for i, z in enumerate(chain[1:]):
        A.bone(f"tail{i+1}", f"tail{i}" if i else "pelvis", (0, 0, z))
    A.T = [(0, 0, z) for z in chain[1:]] + [(0, 0, chain[-1] - 0.15)]
    return A


def seazones(A, head=0.14, back=0.17, nose=0.07, fins=()):
    Z = A.zone
    Z("nose", "head", A.H.p(A.nosep), nose)
    Z("head", "head", A.H.o, head)
    Z("back", "chest", A.bp("chest") + [0, 0.06, 0], back)
    Z("back", "pelvis", (0, 0.06, 0), back)
    Z("belly", "pelvis", (0, -0.08, 0.05), back)
    for i in range(len(A.T) - 1):
        Z("tail" if i > 1 else "back", f"tail{i+1}", (np.array(A.T[i]) + A.T[i + 1]) / 2, max(0.09, back * (1 - i * 0.18)))
    for b, p, r in fins:
        Z("fin", b, p, r, True)


def seadirs(n):
    return (0, 0, -1)


def spineskin(A, wd=0.13, cap=None):
    """bend the trunk smoothly: each joint takes over what lies behind (or ahead of) it"""
    ns = [b[0] for b in A.bones]
    zb = {b[0]: b[2][2] for b in A.bones}
    z = A.v[:, 2]
    m = A.grpin("body", "skull") if cap is None else cap
    W = np.zeros((A.N, len(ns)))
    rest = np.ones(A.N)
    for t in reversed([n for n in ns if n.startswith("tail")]):
        w = ss(zb[t] + wd * 0.5, zb[t] - wd, z) * rest
        W[:, ns.index(t)] += w
        rest = rest - w
    for t in ("head", "chest"):
        w = ss(zb[t] - wd, zb[t] + wd * 0.5, z) * rest
        W[:, ns.index(t)] += w
        rest = rest - w
    W[:, 0] += rest
    full = np.zeros((A.N, len(ns)))
    np.put_along_axis(full, A.si, A.sw, 1)
    mm = A.smooth(m.astype(float), 3)[:, None]
    full = full * (1 - mm) + W * mm
    full = A.smooth(full, 3, 0.5)
    o = np.argsort(-full, axis=1)[:, :4]
    w = np.take_along_axis(full, o, 1)
    A.si = o
    A.sw = w / w.sum(1, keepdims=True)


def cetacean(
    name,
    P,
    size,
    chain,
    hd,
    jaw,
    finp,
    finr,
    dors,
    fl,
    eye,
    box,
    zoom,
    tris=26000,
    disp=None,
    extra=None,
    h=0.0068,
    beak=None,
    **look,
):
    A = swimmer(name, chain, (hd[0], hd[1]), **look)
    A.group("body", 0.05)
    loft(A, "body", P)
    A.H = Frame((0, hd[0], hd[1]), np.eye(3))
    A.hs = 1.0
    JP = np.array((0, jaw["y"], jaw["z"]))
    A.bone("jaw", "head", JP)
    A.J = Frame(JP, rx(jaw["open"]))
    A.info.update(jawOpen=jaw["open"], jawShut=jaw["shut"])
    A.group("skull", 0.05)
    A.group("jaw", jaw.get("k", 0.02))
    if beak:
        beak(A)
    for p in jaw["pr"]:
        A.rc("jaw", "jaw", p[0], p[1], p[2], p[3], 0.03, fr=A.J, sq=(p[4], 1, 1), sig=0.012, mirror=False)
    n = len(finp)
    A.bone("finL", "chest", finp[0], True)
    A.bone("finTipL", "finL", finp[n // 2], True)
    A.group("finL", 0.05, mirror=True)
    fin(A, "finL", ["finL"] + ["finL" if i < n // 2 else "finTipL" for i in range(1, n)], finp, finr, 0.20)
    A.group("dors", 0.04)
    for a, b_, r0, r1 in dors:
        A.rc("dors", "pelvis", a, b_, r0, r1, 0.02, sq=(0.13, 1, 1), tag="dorsal")
    lt = f"tail{len(chain)-1}"
    A.group("flu", 0.03)
    fin(A, "flu", [lt], fl[0], fl[1], 0.14)
    A.eyesAt = []
    A.eye(Frame(), eye[0], eye[1], eye[2])
    if extra:
        extra(A)
    A.build(*box, h, tris, zoom=zoom, disp=disp, it=6)
    headmasks_sea(A)
    spineskin(A)
    A.thin = A.thin * 0.12
    return A


def headmasks_sea(A):
    A.h = A.Hl
    A.j = A.Jl
    A.isJ = A.grpin("jaw")
    A.isE = np.zeros(A.N, bool)
    A.hd = A.v[:, 2] > A.H.o[2] - 0.05
    A.inner = A.isE


def dolphin():
    P = [
        (0.70, -0.010, 0.070, 0.070, "head"),
        (0.60, 0.010, 0.112, 0.115, "head"),
        (0.45, 0.010, 0.150, 0.155, "chest"),
        (0.24, 0.0, 0.178, 0.182, "chest"),
        (0, 0.0, 0.178, 0.185, "pelvis"),
        (-0.25, 0.0, 0.142, 0.158, "tail1"),
        (-0.50, 0.0, 0.088, 0.115, "tail2"),
        (-0.74, 0.0, 0.044, 0.070, "tail3"),
        (-0.96, 0.0, 0.024, 0.036, "tail4"),
    ]

    def bk(A):
        A.rc("skull", "head", (0, -0.010, 0.66), (0, -0.030, 0.88), 0.044, 0.026, 0.05, sq=(1.05, 0.62, 1))
        A.el("skull", "head", (0, 0.045, 0.655), (0.085, 0.075, 0.085), 0.06)

    A = cetacean(
        "dolphin",
        P,
        1,
        [0.24, -0.22, -0.44, -0.64, -0.82],
        (0.0, 0.52),
        dict(
            y=-0.052,
            z=0.52,
            open=14,
            shut=17,
            pr=[
                ((0, -0.010, 0.06), (0, -0.014, 0.20), 0.050, 0.032, 1.05),
                ((0, -0.014, 0.20), (0, -0.010, 0.355), 0.030, 0.020, 1.1),
            ],
        ),
        [(0.125, -0.100, 0.36), (0.195, -0.165, 0.28), (0.262, -0.215, 0.165)],
        [0.070, 0.058, 0.022],
        [((0, 0.17, 0.05), (0, 0.255, -0.055), 0.085, 0.050), ((0, 0.255, -0.055), (0, 0.305, -0.135), 0.050, 0.018)],
        ([(0.010, 0, -0.96), (0.105, 0.0, -1.045), (0.225, 0.0, -1.135)], [0.062, 0.060, 0.018]),
        ((0.1075, 0.004, 0.585), (0.93, 0.02, 0.36), 0.0165),
        ((-0.36, -0.40, -1.24), (0.36, 0.40, 1.0)),
        [(0.42, 0.95, 1.6, 0.0)],
        beak=bk,
        edge=0.3,
        rough=0.30,
        lids=1,
        lid="#5c6b78",
        iris="#2c2018",
        iris2="#0b0706",
        irisSize=1.05,
        white="#2a2626",
        tongue="#d98f98",
        env=1.25,
    )
    v = A.v
    y = v[:, 1]
    z = v[:, 2]
    n1 = noise(v, 5, 3, 3) - 0.5
    A.base("#6f8191")
    line = y - (0.055 * np.cos((z - 0.1) * 3.0) - 0.01)
    A.paint(ss(-0.02, 0.10, line), "#4b5d6e")
    A.paint(ss(-0.050, -0.085, y + 0.02 * np.cos(z * 5)), "#dfe5e6")
    A.paint(ss(0.02, -0.05, line) * ss(-0.11, -0.06, y), "#9fb0ba", 0.6)
    A.paint(A.isJ, "#d4dcdd", 0.9)
    A.paint(A.on("fin", "dorsal") * 1.0, "#52636f", 0.8)
    A.paint(blob(np.abs(v) * [1, 0, 1] + v * [0, 1, 0], (0.09, -0.01, 0.66), (0.05, 0.012, 0.09)), "#4b5a66", 0.7)
    A.shade(ss(0.1, 0.4, n1), 0.95)
    A.gloss = np.full(A.N, 0.55)
    A.nosep = np.array((0, -0.03, 0.36))
    finish_face(A, mouth="#c97f88", rim="#39444e", rimw=1.5)
    L = []
    d = lambda s, i: 0.60 + i * 0.0155
    A.paint(ss(0.018, 0.010, np.linalg.norm((v - [0, 0.155, 0.56]) * [1, 0.5, 1], axis=1)), "#1c2228")
    seazones(A, fins=[("finL", (0.17, -0.14, 0.31), 0.09), ("finTipL", (0.24, -0.20, 0.20), 0.08)])
    return A


def orca():
    P = [
        (0.70, -0.020, 0.095, 0.090, "head"),
        (0.60, 0.000, 0.150, 0.145, "head"),
        (0.45, 0.0, 0.198, 0.195, "chest"),
        (0.24, 0.0, 0.232, 0.232, "chest"),
        (0, 0.0, 0.226, 0.232, "pelvis"),
        (-0.25, 0.0, 0.178, 0.192, "tail1"),
        (-0.50, 0.0, 0.110, 0.135, "tail2"),
        (-0.74, 0.0, 0.054, 0.082, "tail3"),
        (-0.96, 0.0, 0.030, 0.042, "tail4"),
    ]

    def bk(A):
        A.rc("skull", "head", (0, -0.005, 0.64), (0, -0.030, 0.765), 0.092, 0.056, 0.05, sq=(1.05, 0.85, 1))

    A = cetacean(
        "orca",
        P,
        1,
        [0.24, -0.22, -0.44, -0.64, -0.82],
        (0.0, 0.50),
        dict(
            y=-0.075,
            z=0.50,
            open=14,
            shut=17.5,
            pr=[
                ((0, -0.018, 0.05), (0, -0.022, 0.16), 0.085, 0.066, 1.1),
                ((0, -0.022, 0.16), (0, -0.012, 0.255), 0.062, 0.042, 1.15),
            ],
        ),
        [(0.165, -0.120, 0.37), (0.265, -0.195, 0.30), (0.345, -0.255, 0.20)],
        [0.095, 0.105, 0.070],
        [((0, 0.20, 0.06), (0, 0.38, -0.03), 0.100, 0.065), ((0, 0.38, -0.03), (0, 0.525, -0.095), 0.065, 0.020)],
        ([(0.012, 0, -0.96), (0.125, 0.0, -1.050), (0.270, 0.0, -1.145)], [0.072, 0.072, 0.022]),
        ((0.1605, -0.012, 0.575), (0.93, 0.0, 0.36), 0.0155),
        ((-0.46, -0.48, -1.26), (0.46, 0.62, 0.94)),
        [(0.40, 0.90, 1.5, 0.0)],
        beak=bk,
        edge=0.3,
        rough=0.24,
        lid="#0f1114",
        iris="#2a1c14",
        iris2="#0a0605",
        irisSize=1.05,
        white="#1c1818",
        tongue="#d98f98",
        env=1.4,
    )
    v = A.v
    y = v[:, 1]
    z = v[:, 2]
    ax = np.abs(v[:, 0])
    A.base("#101317")
    A.paint(A.isJ, "#eceeee")
    A.paint(ss(-0.075, -0.100, y + 0.03 * np.cos(z * 4 + 0.6)) * (~A.on("fin")), "#eef0f0")
    q = np.stack([ax * 0, y + 0.10 - 0.30 * (-z - 0.22), (z + 0.36)], 1)
    A.paint(blob(np.stack([ax, y, z], 1), (0.17, -0.035, -0.40), (0.12, 0.052, 0.17)) * 1.7 * (~A.on("fin")), "#eef0f0")
    e = np.stack([ax, y - 0.035 - 0.10 * (z - 0.50), z], 1)
    A.paint(ss(1.05, 0.9, np.sqrt(((e - [0.16, 0.030, 0.505]) ** 2 / np.array([0.12, 0.030, 0.075]) ** 2).sum(1))), "#f2f4f4")
    A.paint(blob(np.stack([ax, y, z], 1), (0.06, 0.20, -0.16), (0.13, 0.05, 0.10)) * 1.1, "#6a7178", 0.8)
    A.paint(A.on("fin") * ss(-1, -0.7, -0 * z) * (z < -0.8) * (A.n[:, 1] < -0.2), "#e6e9ea")
    A.gloss = np.full(A.N, 0.75)
    A.nosep = np.array((0, -0.03, 0.26))
    finish_face(A, mouth="#c97f88", rim="#0b0d10", rimw=1.4)
    T = []
    for i in range(9):
        for q in (1, -1):
            zz = 0.565 + i * 0.0195
            x = 0.082 - 0.0045 * max(0, i - 3) ** 1.35
            T.append([(q * x, -0.062, zz), (q * x * 0.98, -0.088, zz + 0.003), 0.0062])
    A.extra(type="teeth", bone="head", list=T)
    seazones(A, head=0.18, back=0.22, fins=[("finL", (0.23, -0.17, 0.33), 0.11), ("finTipL", (0.32, -0.24, 0.22), 0.11)])
    return A


def humpback():
    P = [
        (0.88, -0.035, 0.060, 0.055, "head"),
        (0.76, -0.020, 0.122, 0.108, "head"),
        (0.58, -0.010, 0.178, 0.170, "head"),
        (0.36, -0.010, 0.215, 0.215, "chest"),
        (0.12, -0.010, 0.218, 0.222, "chest"),
        (-0.12, -0.005, 0.190, 0.200, "pelvis"),
        (-0.36, 0.0, 0.138, 0.155, "tail1"),
        (-0.60, 0.0, 0.080, 0.105, "tail2"),
        (-0.82, 0.0, 0.042, 0.062, "tail3"),
        (-1.00, 0.0, 0.030, 0.038, "tail4"),
    ]
    knob = [
        (0, 0.88),
        (0, 0.82),
        (0, 0.755),
        (0, 0.69),
        (0.045, 0.86),
        (0.062, 0.80),
        (0.075, 0.735),
        (0.088, 0.665),
        (0.030, 0.775),
        (0.045, 0.705),
    ]

    def bk(A):
        for x, z in knob:
            yy = np.interp(z, [0.58, 0.76, 0.88], [0.155, 0.086, 0.018]) * np.sqrt(
                max(0, 1 - (x / np.interp(z, [0.58, 0.76, 0.88], [0.178, 0.122, 0.060])) ** 2)
            )
            A.el("skull", "head", (x, yy - 0.006, z), (0.0135, 0.011, 0.0135), 0.010, mirror=x > 0, tag="knob")

    def ex(A):
        A.rc("dors", "pelvis", (0, 0.165, -0.30), (0, 0.215, -0.40), 0.055, 0.022, 0.03, sq=(0.5, 1, 1))

    def disp(v, n):
        a = np.arctan2(v[:, 0], -(v[:, 1] + 0.02))
        m = ss(-0.02, -0.07, v[:, 1]) * ss(-0.18, -0.05, v[:, 2]) * ss(0.95, 0.88, v[:, 2]) * (np.abs(v[:, 0]) < 0.26)
        return -0.0085 * m * ss(-0.2, 0.9, np.cos(a * 21))

    A = cetacean(
        "humpback",
        P,
        1,
        [0.24, -0.26, -0.48, -0.70, -0.90],
        (0.0, 0.52),
        dict(
            y=-0.070,
            z=0.44,
            open=9,
            shut=11.5,
            k=0.015,
            pr=[
                ((0, -0.055, 0.02), (0, -0.060, 0.20), 0.148, 0.122, 1.22),
                ((0, -0.060, 0.20), (0, -0.035, 0.415), 0.118, 0.050, 1.25),
            ],
        ),
        [(0.185, -0.115, 0.36), (0.330, -0.215, 0.30), (0.480, -0.330, 0.19), (0.590, -0.420, 0.06)],
        [0.078, 0.080, 0.066, 0.026],
        [((0, 0.16, -0.28), (0, 0.215, -0.38), 0.050, 0.020)],
        ([(0.012, 0, -1.00), (0.150, 0.01, -1.075), (0.330, 0.02, -1.150)], [0.078, 0.078, 0.022]),
        ((0.1720, -0.066, 0.520), (0.95, -0.10, 0.30), 0.0135),
        ((-0.70, -0.56, -1.28), (0.70, 0.36, 1.02)),
        [(0.36, 1.0, 1.4, 0.0)],
        tris=36000,
        disp=disp,
        extra=ex,
        beak=bk,
        edge=0.3,
        rough=0.42,
        lid="#23282e",
        iris="#33241a",
        iris2="#0c0706",
        irisSize=1.05,
        white="#2a2626",
        tongue="#c98a90",
        env=1.1,
    )
    v = A.v
    y = v[:, 1]
    z = v[:, 2]
    n1 = noise(v, 6, 3, 3) - 0.5
    n2 = noise(v, 20, 8, 2) - 0.5
    A.base("#39434d")
    A.paint(ss(0.05, 0.18, y), "#2b343d", 0.7)
    bel = ss(-0.11, -0.17, y + n1 * 0.10) * (~A.on("fin")) * ss(-0.6, -0.3, z)
    A.paint(bel, "#d7dbda", 0.92)
    A.paint(A.on("fin") * (z > -0.5) * ss(0.25, -0.25, A.n[:, 1] + n1 * 0.8), "#e8eaea", 0.95)
    A.paint(A.on("fin") * (z < -0.9) * ss(0.0, -0.4, A.n[:, 1] + n1 * 1.2), "#e3e6e6", 0.9)
    A.paint((A.isJ | (z > 0.5)) * ss(0.18, 0.26, n2 + 0.5 * n1 + 0.05) * 0.7, "#b9beba", 0.8)
    A.shade(np.clip(-disp(v, A.n) / 0.0085, 0, 1), 0.62)
    A.paint(A.on("knob"), "#4a535b", 0.7)
    A.gloss = np.full(A.N, 0.35)
    A.nosep = np.array((0, -0.02, 0.34))
    finish_face(A, mouth="#4a4a4e", rim="#171b20", rimw=1.7)
    seazones(A, head=0.18, back=0.21, fins=[("finL", (0.27, -0.17, 0.33), 0.12), ("finTipL", (0.50, -0.34, 0.17), 0.14)])
    return A


def whaleshark():
    P = [
        (0.88, -0.012, 0.205, 0.070, "head"),
        (0.74, -0.005, 0.232, 0.112, "head"),
        (0.52, 0.0, 0.232, 0.152, "head"),
        (0.28, 0.0, 0.222, 0.182, "chest"),
        (0.02, 0.0, 0.200, 0.185, "pelvis"),
        (-0.24, 0.0, 0.158, 0.160, "tail1"),
        (-0.50, 0.0, 0.102, 0.115, "tail2"),
        (-0.74, 0.0, 0.060, 0.070, "tail3"),
        (-0.94, 0.0, 0.030, 0.044, "tail4"),
    ]
    A = swimmer(
        "whaleshark",
        [0.24, -0.22, -0.44, -0.64, -0.84],
        (0.0, 0.52),
        edge=0.13,
        rough=0.40,
        lids=0,
        iris="#26211c",
        iris2="#080605",
        irisSize=1.0,
        white="#c9d0d2",
        second="#e4ecec",
        tongue="#7a6a6e",
        env=1.0,
    )
    A.group("body", 0.05)
    loft(A, "body", P)
    A.H = Frame((0, 0, 0.52))
    A.hs = 1.0
    JP = np.array((0, -0.030, 0.70))
    A.bone("jaw", "head", JP)
    A.J = Frame(JP, rx(14))
    A.info.update(jawOpen=14, jawShut=15.5)
    A.group("skull", 0.03)
    A.group("jaw", 0.02)
    A.rc("jaw", "jaw", (-0.135, -0.028, 0.10), (0.135, -0.028, 0.10), 0.040, 0.040, 0.03, fr=A.J, sig=0.012)
    A.rc("jaw", "jaw", (0, -0.040, 0.02), (0, -0.034, 0.10), 0.055, 0.050, 0.04, fr=A.J, sq=(3.2, 1, 1), sig=0.012)
    A.group("mcut", 0.02, op=1)
    A.rc("mcut", "head", (-0.125, -0.036, 0.90), (0.125, -0.036, 0.90), 0.024, 0.024, 0.01)
    A.el("mcut", "head", (0, -0.034, 0.83), (0.150, 0.030, 0.13), 0.01)
    A.bone("finL", "chest", (0.175, -0.070, 0.40), True)
    A.bone("finTipL", "finL", (0.340, -0.135, 0.29), True)
    A.group("finL", 0.05, mirror=True)
    fin(
        A,
        "finL",
        ["finL", "finL", "finTipL", "finTipL"],
        [(0.150, -0.060, 0.40), (0.290, -0.115, 0.33), (0.420, -0.170, 0.21), (0.500, -0.205, 0.10)],
        [0.090, 0.080, 0.052, 0.016],
        0.18,
    )
    A.group("dors", 0.04)
    for a, b_, r0, r1 in [
        ((0, 0.14, -0.14), (0, 0.265, -0.24), 0.090, 0.045),
        ((0, 0.265, -0.24), (0, 0.320, -0.310), 0.045, 0.014),
        ((0, 0.085, -0.52), (0, 0.150, -0.585), 0.045, 0.014),
    ]:
        A.rc("dors", "pelvis" if a[2] > -0.3 else "tail2", a, b_, r0, r1, 0.02, sq=(0.15, 1, 1), tag="dorsal")
    A.group("pv", 0.03, mirror=True)
    fin(A, "pv", ["tail1"], [(0.075, -0.095, -0.30), (0.135, -0.150, -0.38)], [0.045, 0.016], 0.2)
    A.rc("dors", "tail4", (0, 0.0, -0.92), (0, 0.170, -1.10), 0.050, 0.050, 0.03, sq=(0.16, 1, 1), tag="dorsal")
    A.rc("dors", "tail4", (0, 0.170, -1.10), (0, 0.300, -1.24), 0.050, 0.014, 0.02, sq=(0.16, 1, 1), tag="dorsal")
    A.rc("dors", "tail4", (0, 0.0, -0.93), (0, -0.120, -1.05), 0.045, 0.016, 0.03, sq=(0.16, 1, 1), tag="dorsal")
    A.eye(Frame(), (0.2270, -0.018, 0.795), (0.97, 0.0, 0.22), 0.0140)
    ridge = [0.10, 0.32, 0.62, 0.95]

    def disp(v, n):
        a = np.abs(
            np.arctan2(v[:, 0] * np.interp(v[:, 2], [-0.9, 0.2, 0.9], [1.0, 0.85, 0.45]), np.maximum(v[:, 1] + 0.02, -0.2))
        )
        d = np.zeros(len(v))
        m = ss(0.70, 0.50, v[:, 2]) * ss(-0.85, -0.6, v[:, 2]) * (np.abs(v[:, 0]) < 0.24) * (v[:, 1] > -0.04) * (v[:, 1] < 0.2)
        for r in (0.62, 1.02, 1.42):
            d += 0.0085 * np.exp(-(((a - r) / 0.055) ** 2)) * m
        g = np.zeros(len(v))
        for i in range(5):
            f = v[:, 2] - (0.47 - 0.035 * i) - 0.10 * (v[:, 1])
            g += np.exp(-((f / 0.0055) ** 2))
        return d - 0.013 * g * (np.abs(v[:, 0]) > 0.17) * ss(-0.11, -0.08, v[:, 1]) * ss(0.09, 0.06, v[:, 1]) * (
            np.abs(v[:, 0]) < 0.25
        )

    A.build((-0.60, -0.40, -1.34), (0.60, 0.44, 1.0), 0.0068, 40000, disp=disp, zoom=[(0.40, 0.98, 1.3, 0.0)], it=6)
    headmasks_sea(A)
    spineskin(A)
    A.thin = A.thin * 0.12
    v = A.v
    y = v[:, 1]
    z = v[:, 2]
    ax = np.abs(v[:, 0])
    n1 = noise(v, 6, 3, 3) - 0.5
    A.base("#40606f")
    A.paint(ss(0.0, 0.15, y), "#355363", 0.7)
    A.paint(ss(-0.050, -0.085, y + n1 * 0.03), "#dbe3e2")
    A.paint(A.on("dorsal", "fin"), "#3b5a69", 0.7)
    A.paint(A.on("fin") * ss(0.0, -0.4, A.n[:, 1]), "#d5dddd", 0.9)
    a = np.arctan2(v[:, 0] * 1.0, y + 0.02)
    up = ss(-0.055, -0.02, y) * (A.n[:, 1] > -0.55)
    wz = z / 0.088
    row = np.round(wz)
    off = (row % 2) * 0.5
    cn = np.interp(np.abs(z), [0, 0.9], [18, 10])
    u = a * 18 / (2 * np.pi) * np.interp(z, [-0.9, -0.3, 0.3, 0.9], [0.6, 0.9, 1.0, 1.25]) + off
    dx = (u - np.round(u)) * np.interp(z, [-0.9, -0.4, 0.2, 0.9], [0.035, 0.060, 0.068, 0.055])
    dz = (wz - row) * 0.088
    hd = z > 0.50
    I = poisson(v, 0.030, 4, hd & (y > -0.03))
    d3, _ = cKDTree(v[I]).query(v)
    spot = ss(0.0165, 0.0105, np.hypot(dx, dz))
    bar = ss(0.007, 0.003, np.abs((wz - 0.5) - np.round(wz - 0.5)) * 0.088) * ss(0.25, 0.45, np.abs(np.sin(a * 3.2 + row))) * 0.85
    p = np.where(hd, ss(0.0085, 0.0050, d3), np.maximum(spot, bar * (~A.on("dorsal", "fin")))) * up
    A.pat = np.clip(p, 0, 1)
    g = np.clip(-disp(v, A.n) / 0.012, 0, 1)
    A.paint(g * (z > 0.2), "#1c2a32", 0.8)
    A.gloss = np.full(A.N, 0.30)
    A.nosep = np.array((0, -0.01, 0.38))
    mm = A.mouthmask(("skull", "body"), ("jaw",), 0.08)
    cut = blob(v, (0, -0.034, 0.86), (0.13, 0.022, 0.07)) * (A.n[:, 1] < 0.4)
    A.paint(ss(0.25, 0.7, np.maximum(mm, 0)), "#6a5358", 0.9)
    A.pat *= 1 - ss(0.2, 0.6, mm)
    r = A.eyeR
    A.paint(ss(r * 1.7, r * 1.2, A.eyeD), "#26363e", 0.9)
    A.pat *= 1 - ss(r * 2.2, r * 1.4, A.eyeD)
    seazones(
        A, head=0.22, back=0.20, nose=0.12, fins=[("finL", (0.25, -0.10, 0.35), 0.11), ("finTipL", (0.42, -0.17, 0.20), 0.12)]
    )
    A.mm = mm
    sl = np.sqrt((v[:, 0] / 0.152) ** 2 + ((y + 0.034) / 0.036) ** 2 + ((z - 0.84) / 0.125) ** 2)
    A.paint(ss(1.20, 1.0, sl), "#161b20")
    A.pat = A.pat * (1 - ss(1.3, 1.1, sl))
    return A


def clownfish():
    A = swimmer(
        "clownfish",
        [0.18, -0.14, -0.32, -0.48],
        (0.0, 0.30),
        edge=0.10,
        grain=90,
        rough=0.36,
        lids=0,
        iris="#c96a1e",
        iris2="#2a1208",
        irisSize=0.98,
        white="#e08a3a",
        second="#f4f1e8",
        env=1.1,
        spec=0,
    )
    P = [
        (0.545, -0.022, 0.056, 0.070, "head"),
        (0.44, -0.008, 0.098, 0.136, "head"),
        (0.28, 0.0, 0.118, 0.190, "chest"),
        (0.08, 0.0, 0.120, 0.215, "pelvis"),
        (-0.12, 0.0, 0.100, 0.190, "pelvis"),
        (-0.30, 0.0, 0.066, 0.130, "tail1"),
        (-0.44, 0.0, 0.036, 0.090, "tail2"),
    ]
    A.group("body", 0.05)
    loft(A, "body", P)
    A.H = Frame((0, 0, 0.36))
    A.hs = 1.0
    JP = np.array((0, -0.045, 0.44))
    A.bone("jaw", "head", JP)
    A.J = Frame(JP, rx(18))
    A.info.update(jawOpen=18, jawShut=22)
    A.group("skull", 0.03)
    A.group("jaw", 0.015)
    A.rc("skull", "head", (0, -0.018, 0.50), (0, -0.026, 0.572), 0.056, 0.032, 0.03, sq=(1.1, 0.8, 1))
    A.rc("jaw", "jaw", (0, -0.014, 0.02), (0, -0.006, 0.118), 0.044, 0.024, 0.02, fr=A.J, sq=(1.1, 0.8, 1), sig=0.012)
    A.group("dors", 0.02)
    D = lambda b, a, c, r0, r1, b2=None: A.rc("dors", b, a, c, r0, r1, 0.02, sq=(0.075, 1, 1), tag="fin", bone2=b2)
    for i in range(6):
        z = 0.17 - 0.075 * i
        h_ = [0.055, 0.075, 0.082, 0.085, 0.105, 0.095][i]
        D(
            "pelvis" if i < 4 else "tail1",
            (0, 0.185 - 0.018 * max(0, i - 3), z),
            (0, 0.215 - 0.018 * max(0, i - 3) + h_, z - 0.055),
            0.040,
            0.024,
        )
    for i in range(3):
        z = -0.14 - 0.065 * i
        D("tail1", (0, -0.150 + 0.022 * i, z), (0, -0.265 + 0.030 * i, z - 0.05), 0.042, 0.026)
    for a in (-0.62, -0.30, 0, 0.30, 0.62):
        D("tail2", (0, a * 0.10, -0.44), (0, np.sin(a) * 0.24, -0.46 - np.cos(a) * 0.24), 0.050, 0.046, "tail3")
    A.bone("finL", "chest", (0.112, -0.045, 0.20), True)
    A.bone("finTipL", "finL", (0.175, -0.065, 0.12), True)
    A.group("finL", 0.02, mirror=True)
    for a in (-0.75, -0.40, -0.05, 0.30, 0.62):
        d = np.array([0.62, np.sin(a) * 0.9, -0.62 * np.cos(a)])
        d /= np.linalg.norm(d)
        A.rc(
            "finL",
            "finL",
            (0.100, -0.045, 0.20),
            tuple(np.array((0.108, -0.045, 0.20)) + d * 0.155),
            0.018,
            0.036,
            0.02,
            sq=(0.16, 1, 1),
            mirror=True,
            bone2="finTipL",
            tag="fin",
            fr=None,
        )
    A.group("pv", 0.02, mirror=True)
    A.rc("pv", "chest", (0.035, -0.180, 0.14), (0.065, -0.315, 0.02), 0.030, 0.034, 0.02, sq=(0.18, 1, 1), mirror=True, tag="fin")
    A.eye(Frame(), (0.0830, 0.026, 0.440), (0.92, 0.06, 0.40), 0.0300, k=0.006)

    def disp(v, n):
        f = np.maximum(
            np.abs(v[:, 1])
            - np.interp(v[:, 2], [-0.7, -0.44, -0.30, -0.12, 0.08, 0.28, 0.56], [0.0, 0.085, 0.12, 0.18, 0.205, 0.18, 0.05]),
            0,
        )
        tl = ss(-0.44, -0.50, v[:, 2])
        a = np.arctan2(v[:, 1], -(v[:, 2] + 0.30))
        m = ss(0.0, 0.02, f) * (np.abs(v[:, 0]) < 0.05)
        ray = np.where(v[:, 2] < -0.46, np.sin(a * 46), np.sin((v[:, 2] + 0.5 * np.abs(v[:, 1])) * 2 * np.pi / 0.021))
        return 0.0016 * ray * np.maximum(m, tl)

    A.build((-0.34, -0.46, -0.86), (0.34, 0.46, 0.70), 0.0050, 30000, disp=disp, zoom=[(0.24, 0.66, 1.4, 0.0)], it=6)
    headmasks_sea(A)
    spineskin(A, 0.10)
    v = A.v
    y = v[:, 1]
    z = v[:, 2]
    n1 = noise(v, 6, 3, 2) - 0.5
    f = A.on("fin")
    A.base("#dd5f13")
    A.paint(ss(-0.05, -0.18, y) * (~f), "#ef8a2a", 0.8)
    A.paint(ss(0.08, 0.18, y) * (~f), "#c94d0d", 0.6)
    b = np.zeros(A.N)
    k = np.zeros(A.N)
    for z0, w, bn in ((0.265, 0.040, 0.30), (-0.075, 0.052, -0.55), (-0.405, 0.030, 0.0)):
        q = np.abs(
            z - (z0 + bn * np.where(z0 < 0, -1, 1) * (y**2) * 2.0 + (0.06 * np.exp(-((y / 0.08) ** 2)) if z0 == -0.075 else 0))
        )
        b = np.maximum(b, ss(w + 0.005, w - 0.005, q))
        k = np.maximum(k, ss(w + 0.024, w + 0.014, q))
    k *= ~A.isJ
    A.paint(k, "#15100e", 0.96)
    A.pat = b * (~f + f * 0.6)
    mid = np.abs(v[:, 0]) < 0.05
    dz = np.full(A.N, -1.0)
    zb = np.round(z / 0.012).astype(int)
    for sg in (1, -1):
        sel = f & mid & (z > -0.46) & (y * sg > 0.05)
        top = {}
        for i in np.where(sel)[0]:
            top[zb[i]] = max(top.get(zb[i], 0), y[i] * sg)
        ks = np.array(sorted(top))
        tv = np.convolve(np.pad(np.array([top[q] for q in ks]), 2, mode="edge"), np.ones(5) / 5, "valid")
        dz = np.where(sel, y * sg - np.interp(zb, ks, tv), dz)
    tl = f & mid & (z <= -0.46)
    ang = np.round(np.arctan2(y, -(z + 0.44)) / 0.07).astype(int)
    rr = np.hypot(y, z + 0.44)
    rm = {}
    for i in np.where(tl)[0]:
        rm[ang[i]] = max(rm.get(ang[i], 0), rr[i])
    ks = np.array(sorted(rm))
    dz = np.where(tl, rr - np.interp(ang, ks, [rm[q] for q in ks]), dz)
    ff = A.grpin("finL", "finR")
    d2 = np.linalg.norm(np.abs(v) * [1, 0, 1] + v * [0, 1, 0] - np.array((0.112, -0.045, 0.20)), axis=1)
    dz = np.where(ff, d2 - 0.180, dz)
    pv = A.grpin("pvL", "pvR")
    dz = np.where(pv, -y - 0.345, dz)
    A.paint(f * ss(-0.030, -0.014, dz), "#15100e", 0.92)
    A.thin = np.maximum(A.thin, f * 0.8)
    A.gloss = np.full(A.N, 0.35)
    A.shade(np.clip(0.5 + 0.5 * disp(v, A.n) / 0.0016, 0, 1) * f, 1.14)
    A.nosep = np.array((0, -0.03, 0.24))
    finish_face(A, mouth="#c97a6a", rim="#1a100b", rimw=1.12)
    A.fur[:] = 0
    seazones(A, head=0.13, back=0.17, nose=0.06, fins=[("finL", (0.17, -0.05, 0.14), 0.09)])
    return A


def manta():
    A = swimmer(
        "manta",
        [0.20, -0.24, -0.42, -0.62],
        (0.0, 0.34),
        edge=0.2,
        rough=0.34,
        lids=0,
        iris="#1f1a18",
        iris2="#070505",
        irisSize=1.05,
        white="#2a2c30",
        env=1.1,
    )
    A.group("body", 0.06)
    loft(
        A,
        "body",
        [
            (0.40, 0.0, 0.150, 0.062, "head"),
            (0.26, 0.0, 0.185, 0.088, "chest"),
            (0.05, 0.0, 0.170, 0.092, "pelvis"),
            (-0.18, 0.0, 0.100, 0.060, "pelvis"),
            (-0.34, 0.0, 0.034, 0.028, "tail1"),
            (-0.62, 0.0, 0.014, 0.013, "tail2"),
            (-0.98, 0.0, 0.006, 0.006, "tail3"),
        ],
    )
    W = [
        (0.12, 0.0, 0.14, 0.270, 0.070),
        (0.32, 0.0, 0.11, 0.245, 0.046),
        (0.54, 0.0, 0.05, 0.185, 0.030),
        (0.74, 0.0, -0.05, 0.115, 0.020),
        (0.90, 0.0, -0.175, 0.030, 0.010),
    ]
    p = "chest"
    for i in range(4):
        n = f"wing{i+1}L"
        A.bone(n, p if i == 0 else f"wing{i}L", W[i][:3], True)
    A.group("wgL", 0.06, mirror=True)
    for i in range(4):
        a, b_ = W[i], W[i + 1]
        th = (a[4] + b_[4]) / 2 / ((a[3] + b_[3]) / 2)
        A.rc(
            "wgL",
            f"wing{i+1}L",
            a[:3],
            b_[:3],
            a[3],
            b_[3],
            0.05,
            sq=(1, th, 1),
            mirror=True,
            bone2=f"wing{min(4,i+2)}L",
            tag="fin",
        )
    A.H = Frame((0, 0, 0.34))
    A.hs = 1.0
    JP = np.array((0, -0.022, 0.30))
    A.bone("jaw", "head", JP)
    A.J = Frame(JP, rx(8))
    A.info.update(jawOpen=8, jawShut=9)
    A.group("skull", 0.03)
    A.group("jaw", 0.02)
    A.rc("jaw", "jaw", (-0.095, -0.018, 0.115), (0.095, -0.018, 0.115), 0.022, 0.022, 0.03, fr=A.J, sig=0.012)
    A.group("mcut", 0.02, op=1)
    A.rc("mcut", "head", (-0.100, -0.010, 0.455), (0.100, -0.010, 0.455), 0.020, 0.020, 0.01)
    A.bone("hornL", "head", (0.135, -0.005, 0.40), True)
    A.group("hoL", 0.03, mirror=True)
    A.rc(
        "hoL", "hornL", (0.130, -0.005, 0.38), (0.140, -0.030, 0.50), 0.034, 0.034, 0.02, sq=(0.38, 1, 1), mirror=True, tag="horn"
    )
    A.rc(
        "hoL",
        "hornL",
        (0.140, -0.030, 0.50),
        (0.118, -0.050, 0.585),
        0.034,
        0.014,
        0.02,
        sq=(0.38, 1, 1),
        mirror=True,
        tag="horn",
    )
    A.group("dors", 0.02)
    A.rc("dors", "tail1", (0, 0.02, -0.36), (0, 0.055, -0.42), 0.030, 0.012, 0.02, sq=(0.25, 1, 1))
    A.eye(Frame(), (0.1660, 0.004, 0.385), (0.95, 0.0, 0.30), 0.0150)

    def disp(v, n):
        d = np.zeros(len(v))
        for i in range(5):
            f = v[:, 2] - (0.20 - 0.045 * i) + 0.25 * (np.abs(v[:, 0]) - 0.09) ** 2 * 4
            d += -0.010 * np.exp(-((f / 0.006) ** 2))
        return d * (n[:, 1] < -0.3) * ss(0.050, 0.062, np.abs(v[:, 0])) * ss(0.150, 0.135, np.abs(v[:, 0]))

    A.build((-1.02, -0.22, -1.02), (1.02, 0.18, 0.66), 0.0068, 30000, disp=disp, it=6)
    headmasks_sea(A)
    v = A.v
    y = v[:, 1]
    z = v[:, 2]
    ax = np.abs(v[:, 0])
    n1 = noise(v, 4, 3, 3) - 0.5
    top = ss(-0.10, 0.25, A.n[:, 1])
    A.base("#e9edee")
    A.paint(top, "#1d232a")
    sh = ss(1.05, 0.75, np.sqrt(((np.stack([ax, z], 1) - [0.20, 0.255]) ** 2 / np.array([0.17, 0.075]) ** 2).sum(1)) + n1 * 0.9)
    A.paint(top * sh, "#c9d3d8", 0.92)
    A.paint(top * ss(0.80, 0.90, ax), "#dfe6e8", 0.7)
    A.paint((1 - top) * ss(0.62, 0.90, ax - 0.25 * np.minimum(z, 0) + n1 * 0.2), "#8d969c", 0.6)
    g = np.clip(-disp(v, A.n) / 0.01, 0, 1)
    A.paint(g, "#3a4046", 0.9)
    I = poisson(v, 0.055, 9, (A.n[:, 1] < -0.4) & (ax < 0.40) & (z < 0.06) & (z > -0.22))
    d, j = cKDTree(v[I]).query(v)
    rr = np.random.default_rng(1).uniform(0.004, 0.013, len(I))[j]
    A.paint(ss(rr * 1.3, rr * 0.8, d + n1 * 0.004) * (1 - top), "#23282e", 0.95)
    A.paint(A.on("horn") * top, "#1d232a", 0.9)
    A.gloss = np.full(A.N, 0.40)
    A.thin = A.thin * 0.12
    A.nosep = np.array((0, -0.01, 0.12))
    m = A.mouthmask(("skull", "body"), ("jaw",), 0.06)
    A.paint(ss(0.25, 0.7, m), "#4a4448", 0.9)
    r = A.eyeR
    A.paint(ss(r * 1.6, r * 1.1, A.eyeD), "#0d1013")
    Z = A.zone
    Z("nose", "head", (0, -0.01, 0.44), 0.11)
    Z("head", "head", (0, 0.02, 0.32), 0.17)
    Z("back", "pelvis", (0, 0.03, 0.05), 0.20)
    Z("back", "chest", (0, 0.03, 0.18), 0.18)
    [Z("fin", f"wing{i+1}L", ((np.array(W[i][:3]) + W[i + 1][:3]) / 2), [0.20, 0.19, 0.15, 0.10][i], True) for i in range(4)]
    [Z("tail", f"tail{i+1}", (0, 0, [-0.30, -0.50, -0.75][i]), 0.08) for i in range(3)]
    return A


def turtle():
    A = Beast(
        "turtle",
        fam="swim",
        edge=0.3,
        rough=0.42,
        lid="#5c5a40",
        iris="#2a1d12",
        iris2="#0c0705",
        irisSize=1.05,
        white="#2c261c",
        env=1.05,
        hide=1.8,
    )
    A.bone("pelvis", "", (0, 0, 0))
    A.bone("chest", "pelvis", (0, 0, 0.20))
    A.bone("neck1", "chest", (0, -0.01, 0.40))
    A.bone("head", "neck1", (0, 0.0, 0.53))
    A.group("shell", 0.05)
    A.el("shell", "pelvis", (0, 0.030, -0.02), (0.375, 0.165, 0.470), 0.05, tag="shell")
    A.el("shell", "pelvis", (0, 0.0, -0.30), (0.22, 0.075, 0.24), 0.10, tag="shell")
    A.group("scut", 0.02, op=1)
    A.el("scut", "pelvis", (0, -0.175, 0), (0.70, 0.130, 0.80), 0.02)
    A.group("plas", 0.03)
    A.el("plas", "pelvis", (0, -0.035, 0.0), (0.290, 0.060, 0.400), 0.03, tag="plastron")
    A.group("nk", 0.04)
    A.rc("nk", "neck1", (0, -0.015, 0.34), (0, -0.005, 0.55), 0.090, 0.070, 0.05, sq=(1.05, 0.95, 1))
    A.H = Frame((0, 0.005, 0.605), rx(4))
    A.hs = 1.0
    JP = A.H.p((0, -0.030, 0.0))
    A.bone("jaw", "head", JP)
    A.J = Frame(JP, A.H.R @ rx(14))
    A.info.update(jawOpen=14, jawShut=17.5)
    H = A.H
    A.group("skull", 0.035)
    A.group("jaw", 0.015)
    s = lambda *a, **k: A.el("skull", "head", *a, fr=H, sig=0.013, **k)
    s((0, 0.008, 0.0), (0.078, 0.072, 0.090))
    s((0, 0.0, 0.070), (0.055, 0.050, 0.062))
    A.rc("skull", "head", (0, -0.002, 0.10), (0, -0.024, 0.140), 0.034, 0.016, 0.03, fr=H, sig=0.013)
    A.rc("jaw", "jaw", (0, -0.012, 0.03), (0, -0.010, 0.118), 0.042, 0.022, 0.03, fr=A.J, sig=0.012, sq=(1.05, 0.7, 1))
    A.el("jaw", "jaw", (0, -0.016, 0.0), (0.056, 0.026, 0.05), 0.03, fr=A.J, sig=0.012)
    A.nosep = np.array((0, -0.005, 0.13))
    A.eye(H, (0.0590, 0.018, 0.052), (0.86, 0.14, 0.50), 0.0195)
    A.group("nosL", 0.004, op=1, mirror=True)
    A.el("nosL", "head", (0.009, 0.010, 0.139), (0.0045, 0.004, 0.008), 0.004, fr=H, mirror=True)
    F = [(0.250, -0.015, 0.260), (0.400, -0.030, 0.330), (0.590, -0.045, 0.250), (0.760, -0.055, 0.080)]
    A.bone("finL", "chest", F[0], True)
    A.bone("finMidL", "finL", F[1], True)
    A.bone("finTipL", "finMidL", F[2], True)
    A.group("finL", 0.05, mirror=True)
    A.rc(
        "finL",
        "finL",
        (0.210, -0.010, 0.240),
        F[1],
        0.082,
        0.070,
        0.05,
        sq=(1, 0.52, 1),
        mirror=True,
        bone2="finMidL",
        tag="flip",
    )
    A.rc("finL", "finMidL", F[1], F[2], 0.072, 0.074, 0.04, sq=(1, 0.27, 1), mirror=True, bone2="finTipL", tag="flip")
    A.rc("finL", "finTipL", F[2], F[3], 0.074, 0.020, 0.04, sq=(1, 0.20, 1), mirror=True, tag="flip")
    G = [(0.190, -0.020, -0.350), (0.290, -0.040, -0.470), (0.350, -0.055, -0.590)]
    A.bone("hinL", "pelvis", G[0], True)
    A.bone("hinTipL", "hinL", G[1], True)
    A.group("hinL", 0.04, mirror=True)
    A.rc("hinL", "hinL", G[0], G[1], 0.062, 0.066, 0.04, sq=(1, 0.40, 1), mirror=True, bone2="hinTipL", tag="flip")
    A.rc("hinL", "hinTipL", G[1], G[2], 0.068, 0.030, 0.04, sq=(1, 0.24, 1), mirror=True, tag="flip")
    A.bone("tail1", "pelvis", (0, -0.02, -0.46))
    A.group("tl", 0.03)
    A.rc("tl", "tail1", (0, -0.02, -0.44), (0, -0.03, -0.56), 0.040, 0.012, 0.03)
    A.T = [(0, -0.02, -0.46), (0, -0.03, -0.56)]
    cen = [(0, 0.23), (0, 0.06), (0, -0.12), (0, -0.28), (0, -0.40)] + [
        (q * x, z) for q in (1, -1) for x, z in ((0.185, 0.20), (0.215, 0.02), (0.200, -0.165), (0.140, -0.32))
    ]
    mar = [(0.385 * np.sin(t), 0.465 * np.cos(t) - 0.03) for t in np.linspace(0.12, 2 * np.pi - 0.12, 24)]
    CP = np.array(cen + mar)

    def cells(v):
        d, j = cKDTree(CP).query(v[:, [0, 2]] * [1, 1], k=2)
        return d, j

    isS = (
        lambda v, n: (v[:, 1] > 0.012)
        * ss(1.09, 1.04, (v[:, 0] / 0.375) ** 2 + ((v[:, 2] + 0.02) / 0.470) ** 2)
        * (n[:, 1] > 0.05)
    )

    def disp(v, n):
        d, j = cells(v)
        e = d[:, 1] - d[:, 0]
        return isS(v, n) * (-0.0085 * np.exp(-((e / 0.009) ** 2)) + 0.004 * ss(0.10, 0.0, d[:, 0]))

    A.build((-0.84, -0.16, -0.68), (0.84, 0.24, 0.80), 0.0058, 36000, disp=disp, it=6)
    headmasks_sea(A)
    A.hd = A.grpin("skull", "jaw")
    v = A.v
    y = v[:, 1]
    z = v[:, 2]
    d, j = cells(v)
    e = d[:, 1] - d[:, 0]
    S = isS(v, A.n)
    n1 = noise(v, 7, 3, 3) - 0.5
    a = np.arctan2(v[:, 2] - CP[j[:, 0]][:, 1], v[:, 0] - CP[j[:, 0]][:, 0])
    A.base("#7d8258")
    skin = 1 - S
    I = poisson(v, np.where(A.on("flip"), 0.036, 0.030), 4, (S < 0.3) & (~A.on("plastron")))
    dd, _ = cKDTree(v[I]).query(v, k=2)
    ed = dd[:, 1] - dd[:, 0]
    A.paint(skin * ss(0.004, 0.010, ed), "#4d5136", 0.92)
    A.paint(skin * ss(0.007, 0.002, ed), "#cfc894", 0.8)
    A.paint(np.maximum(A.on("plastron") * 1.0, ss(-0.15, -0.6, A.n[:, 1])) * (1 - S), "#e0d29a", 0.92)
    ray = ss(0.1, 0.75, np.sin(a * 9 + j[:, 0] * 2.1) + n1 * 1.6)
    col = C("#4a3a1e") * (1 - ray[:, None]) + C("#a07a38") * ray[:, None]
    rad = ss(0.0, 0.12, d[:, 0])
    A.col = A.col * (1 - S[:, None]) + col * S[:, None]
    A.paint(S * ss(0.05, 0.0, d[:, 0]), "#3a2f1a", 0.6)
    A.paint(S * ss(0.010, 0.003, e), "#2a2214", 0.85)
    A.paint(S * ss(0.25, 0.5, n1), "#6f7a48", 0.35)
    A.gloss = 0.15 + 0.45 * S
    A.bump = (1 - S) * 0.35
    A.pat[:] = 0
    A.thin = A.thin * 0.35
    finish_face(A, mouth="#b98a7a", rim="#2c2a1c", rimw=1.3)
    Z = A.zone
    Z("nose", "head", H.p(A.nosep), 0.05)
    Z("head", "head", H.o, 0.10)
    Z("neck", "neck1", (0, 0, 0.46), 0.09)
    Z("back", "pelvis", (0, 0.05, 0.10), 0.24)
    Z("back", "pelvis", (0, 0.05, -0.18), 0.24)
    Z("back", "pelvis", (0.20, 0.03, 0), 0.17)
    Z("back", "pelvis", (-0.20, 0.03, 0), 0.17)
    Z("belly", "pelvis", (0, -0.09, 0), 0.20)
    [
        Z("fin", b, p, r, True)
        for b, p, r in (
            ("finL", (0.32, -0.02, 0.30), 0.09),
            ("finMidL", (0.50, -0.04, 0.29), 0.10),
            ("finTipL", (0.67, -0.05, 0.17), 0.10),
            ("hinL", (0.24, -0.03, -0.41), 0.08),
            ("hinTipL", (0.32, -0.05, -0.53), 0.08),
        )
    ]
    Z("tail", "tail1", (0, -0.03, -0.52), 0.06)
    return A


def octopus():
    A = Beast(
        "octopus",
        fam="octo",
        hide=2.6,
        edge=0.25,
        rough=0.42,
        lid="#a8442a",
        iris="#d8b04a",
        iris2="#8a5a1a",
        pupil="bar",
        irisSize=1.02,
        white="#c98a5a",
        env=1.0,
        second="#f0c9a0",
    )
    A.bone("pelvis", "", (0, 0.17, 0))
    A.bone("head", "pelvis", (0, 0.24, 0.0))
    A.bone("mantle", "head", (0, 0.36, -0.06))
    A.bone("mantle2", "mantle", (0, 0.52, -0.15))
    A.bone("siphon", "head", (0.085, 0.265, 0.05))
    A.group("hd", 0.06)
    el = lambda *a, **k: A.el("hd", *a, **k)
    el("head", (0, 0.265, 0.0), (0.140, 0.115, 0.135), 0.06)
    el("pelvis", (0, 0.175, 0), (0.165, 0.080, 0.165), 0.06)
    el("mantle", (0, 0.445, -0.100), (0.165, 0.165, 0.160), 0.07, rot=rx(-24))
    el("mantle2", (0, 0.560, -0.160), (0.135, 0.150, 0.130), 0.07, rot=rx(-24))
    el("head", (0.092, 0.335, 0.045), (0.052, 0.050, 0.055), 0.035, mirror=True)
    A.group("si", 0.03)
    A.rc("si", "siphon", (0.075, 0.245, 0.06), (0.125, 0.225, 0.13), 0.030, 0.022, 0.03)
    A.group("sih", 0.005, op=1)
    A.rc("sih", "siphon", (0.120, 0.227, 0.122), (0.150, 0.217, 0.165), 0.013, 0.014, 0.005)
    A.H = Frame((0, 0.30, 0.03))
    A.hs = 1.0
    A.nosep = np.array((0, -0.02, 0.13))
    A.eye(Frame(), (0.1190, 0.352, 0.075), (0.78, 0.10, 0.62), 0.0310, k=0.012)
    R = np.random.default_rng(3)
    NB = 8
    A.arms = []
    r0 = 0.066
    for i in range(8):
        a = np.radians(22.5 + 45 * i)
        d = np.array([np.sin(a), 0, np.cos(a)])
        sd = np.array([np.cos(a), 0, -np.sin(a)])
        cv = [0.55, -0.5, 0.6, -0.45, 0.45, -0.6, 0.5, -0.55][i]
        L = [0.92, 0.86, 0.84, 0.90, 0.90, 0.84, 0.86, 0.92][i]
        p = np.array([0, 0.165, 0]) + d * 0.095
        q = [p.copy()]
        ang = a
        st = L / 12
        for s_ in range(12):
            t = s_ / 12
            ang += cv * st * (0.4 + 2.6 * t)
            yy = np.interp((s_ + 1) / 12, [0, 0.25, 0.5, 0.75, 1], [0.165, 0.085, 0.045, 0.034, 0.030 + 0.05 * (i % 2)])
            p = p + np.array([np.sin(ang), 0, np.cos(ang)]) * st
            p[1] = yy
            q.append(p.copy())
        q = np.array(q)
        gi = np.linspace(0, 12, NB + 1)
        J = np.stack([np.interp(gi, range(13), q[:, k]) for k in range(3)], 1)
        g = f"a{i}"
        A.group(g, 0.05 if i % 2 else 0.05)
        for b_ in range(NB):
            A.bone(f"arm{i}_{b_}", f"arm{i}_{b_-1}" if b_ else "pelvis", J[b_])
        rad = lambda t: r0 * (1 - t) ** 0.82 + 0.0075
        for b_ in range(NB):
            A.rc(
                g,
                f"arm{i}_{b_}",
                J[b_],
                J[b_ + 1],
                rad(b_ / NB),
                rad((b_ + 1) / NB),
                0.02,
                bone2=f"arm{i}_{min(NB-1,b_+1)}",
                tag="arm",
                sig=0.02,
            )
        for k in range(17):
            t = 0.10 + 0.86 * (k / 17) ** 0.92
            x = t * NB
            b_ = min(NB - 1, int(x))
            P = J[b_] + (J[b_ + 1] - J[b_]) * (x - b_)
            dd = unit(J[b_ + 1] - J[b_])
            sidev = unit(np.cross(dd, [0, 1, 0]))
            rr = rad(t)
            sr = 0.0165 * (1 - t) ** 0.7 + 0.0025
            for q_ in (1, -1):
                c = P + sidev * q_ * rr * 0.62 + np.array([0, -rr * 0.70, 0])
                A.el(g, f"arm{i}_{b_}", c, (sr, sr * 0.75, sr), 0.004, tag="suck", sig=0.01)
    A.group("web", 0.06)
    A.el("web", "pelvis", (0, 0.120, 0), (0.200, 0.050, 0.200), 0.05)
    A.build((-1.06, -0.02, -1.06), (1.06, 0.74, 1.06), 0.0068, 46000, it=5)
    v = A.v
    n1 = noise(v, 6, 3, 3) - 0.5
    n2 = noise(v, 16, 5, 3) - 0.5
    A.hd = A.grpin("hd")
    A.isJ = A.isE = np.zeros(A.N, bool)
    A.base("#b04a2c")
    A.paint(ss(0.0, 0.3, n1), "#c96a3e", 0.7)
    A.paint(ss(0.05, 0.3, n2), "#8a2f1c", 0.6)
    A.paint(ss(0.25, 0.45, -A.n[:, 1]) * (~A.hd), "#e2a486", 0.85)
    A.paint(A.on("suck"), "#f0d2bd", 0.95)
    A.paint(A.hd * ss(0.12, 0.32, n1), "#d98a5a", 0.6)
    A.pat = np.clip(ss(0.62, 0.72, noise(v, 22, 9, 1)) * (1 - A.on("suck")) * ss(-0.2, 0.2, A.n[:, 1]) * 0.8, 0, 1)
    A.bump = np.where(A.on("suck"), 0, 0.55)
    A.gloss = np.full(A.N, 0.35)
    r = A.eyeR
    A.paint(ss(r * 1.35, r * 1.1, A.eyeD), "#5a1d12", 0.9)
    A.pat *= 1 - ss(r * 1.6, r * 1.2, A.eyeD)
    A.mm = np.zeros(A.N)
    Z = A.zone
    Z("head", "mantle2", (0, 0.56, -0.16), 0.15)
    Z("head", "mantle", (0, 0.44, -0.10), 0.17)
    Z("nose", "head", (0, 0.29, 0.10), 0.10)
    Z("eye", "head", (0.10, 0.345, 0.06), 0.06, True)
    for i in range(8):
        for b_ in range(NB):
            p = (A.bp(f"arm{i}_{b_}") + (A.bp(f"arm{i}_{b_+1}") if b_ < NB - 1 else A.bp(f"arm{i}_{b_}"))) / 2
            Z("arm", f"arm{i}_{b_}", p, max(0.055, 0.085 - 0.006 * b_))
    return A


def penguin():
    A = Beast(
        "penguin",
        fam="bird",
        grain=420,
        deep=0.72,
        edge=0.2,
        rough=0.55,
        lid="#15181c",
        iris="#4a2a18",
        iris2="#150a06",
        irisSize=1.02,
        white="#1a1614",
        tongue="#d9808a",
        spec=0.7,
        clump=0.2,
        env=0.9,
        claw="#1b1a1a",
    )
    A.bone("pelvis", "", (0, 0.32, -0.01))
    A.bone("spine", "pelvis", (0, 0.50, -0.01))
    A.bone("belly", "spine", (0, 0.46, 0.07))
    A.bone("chest", "spine", (0, 0.72, 0.0))
    A.bone("neck1", "chest", (0, 0.93, 0.0))
    A.bone("neck2", "neck1", (0, 1.02, 0.01))
    A.bone("head", "neck2", (0, 1.10, 0.02))
    b = lambda *a, **k: A.el("body", *a, **k)
    A.group("body", 0.05)
    b("pelvis", (0, 0.335, 0.0), (0.195, 0.215, 0.180), 0.09)
    b("spine", (0, 0.520, 0.01), (0.218, 0.260, 0.195), 0.10)
    b("chest", (0, 0.720, 0.015), (0.190, 0.200, 0.170), 0.10)
    b("belly", (0, 0.44, 0.055), (0.180, 0.220, 0.165), 0.08)
    A.rc("body", "chest", (0, 0.82, 0.005), (0, 1.06, 0.010), 0.135, 0.098, 0.09, bone2="neck1")
    A.bone("wingL", "chest", (0.185, 0.815, -0.005), True)
    A.bone("wingTipL", "wingL", (0.245, 0.610, -0.030), True)
    A.group("wgL", 0.03, mirror=True)
    A.rc(
        "wgL",
        "wingL",
        (0.165, 0.810, 0.0),
        (0.240, 0.625, -0.025),
        0.050,
        0.062,
        0.04,
        sq=(0.36, 1, 1),
        mirror=True,
        bone2="wingTipL",
        tag="wing",
    )
    A.rc(
        "wgL",
        "wingTipL",
        (0.240, 0.625, -0.025),
        (0.262, 0.400, -0.055),
        0.062,
        0.030,
        0.03,
        sq=(0.30, 1, 1),
        mirror=True,
        tag="wing",
    )
    for n, p, q in (
        ("thighL", (0.085, 0.250, -0.015), "pelvis"),
        ("shinL", (0.095, 0.175, 0.030), "thighL"),
        ("hockL", (0.092, 0.095, -0.020), "shinL"),
        ("hfootL", (0.092, 0.038, 0.015), "hockL"),
    ):
        A.bone(n, q, p, True)
    A.group("hL", 0.04, mirror=True)
    A.rc("hL", "thighL", (0.085, 0.250, 0.0), (0.092, 0.120, 0.0), 0.085, 0.055, 0.05, mirror=True, bone2="shinL")
    A.rc("hL", "hockL", (0.092, 0.110, -0.005), (0.092, 0.045, 0.015), 0.040, 0.032, 0.03, mirror=True, tag="foot")
    for a in (-26, 2, 30):
        r = np.radians(a)
        A.rc(
            "hL",
            "hfootL",
            (0.092, 0.030, 0.02),
            (0.092 + np.sin(r) * 0.105, 0.018, 0.02 + np.cos(r) * 0.120),
            0.028,
            0.016,
            0.020,
            mirror=True,
            tag="foot",
        )
        [
            A.extra(
                type="claw",
                bone="hfootL" if q > 0 else "hfootR",
                path=[
                    (q * (0.092 + np.sin(r) * 0.112), 0.019, 0.02 + np.cos(r) * 0.128),
                    (q * (0.092 + np.sin(r) * 0.124), 0.018, 0.02 + np.cos(r) * 0.142),
                    (q * (0.092 + np.sin(r) * 0.134), 0.006, 0.02 + np.cos(r) * 0.155),
                ],
                r0=0.0085,
                r1=0.001,
            )
            for q in (1, -1)
        ]
    A.el("hL", "hfootL", (0.092, 0.022, 0.065), (0.055, 0.014, 0.060), 0.02, mirror=True, tag="foot")
    A.bone("tail1", "pelvis", (0, 0.20, -0.15))
    A.group("tl", 0.04)
    A.rc("tl", "tail1", (0, 0.23, -0.13), (0, 0.085, -0.235), 0.070, 0.022, 0.04, sq=(1, 0.6, 1))
    A.T = [(0, 0.20, -0.15), (0, 0.085, -0.235)]
    B = HeadB(A, (0, 1.150, 0.030), -2, 1.0, jp=(0, -0.018, 0.050), jo=13, shut=15.5, k=0.045, jk=0.012)
    B.el((0, 0.0, 0.0), (0.100, 0.095, 0.108))
    B.el((0, -0.008, 0.055), (0.068, 0.060, 0.065))
    B.rc((0, -0.006, 0.090), (0, -0.004, 0.170), 0.030, 0.019, 0.03, sq=(0.85, 1, 1), tag="bill")
    B.rc((0, -0.004, 0.170), (0, -0.026, 0.262), 0.019, 0.007, 0.02, sq=(0.85, 1, 1), tag="bill")
    B.jrc((0, -0.012, 0.03), (0, -0.008, 0.115), 0.021, 0.013, 0.02, both=False, tag="bill")
    B.jrc((0, -0.008, 0.115), (0, -0.010, 0.195), 0.013, 0.005, 0.02, both=False, tag="bill")
    A.nosep = np.array((0, -0.01, 0.20))
    B.eye((0.0790, 0.020, 0.052), (0.88, 0.08, 0.46), 0.0170)
    B.tongue((0, 0.0, 0.09), (0.008, 0.004, 0.055))
    B.mouth((0, -0.018, 0.20))
    A.build((-0.34, -0.008, -0.32), (0.34, 1.30, 0.36), 0.0060, 26000)
    headmasks(A)
    v = A.v
    h = A.h
    A.topy = 0.72
    y = v[:, 1]
    z = v[:, 2]
    ax = np.abs(v[:, 0])
    a = np.degrees(np.arctan2(ax, z + 0.02))
    n1 = noise(v, 8, 3, 2) - 0.5
    A.base("#4f6172")
    A.paint(ss(0.2, 0.5, noise(v, 60, 3, 1)), "#7d90a0", 0.5)
    wh = ss(92, 80, a + n1 * 8 - 18 * ss(0.45, 0.75, y) + 10 * ss(0.4, 0.2, y)) * (y < 0.96) * (~A.on("wing", "foot"))
    A.paint(
        ss(104, 92, a + n1 * 8 - 18 * ss(0.45, 0.75, y) + 10 * ss(0.4, 0.2, y)) * (y < 1.0) * (~A.on("wing", "foot")), "#14171b"
    )
    A.paint(wh, "#f4f3ee")
    A.paint(wh * ss(0.72, 0.93, y), "#f3b23a", 0.95)
    A.paint(wh * ss(0.60, 0.78, y), "#f7dfa0", 0.40)
    A.paint((A.hd | (y > 0.93)) * 1.0, "#14161a")
    q = np.stack([ax, y, z], 1)
    ear_ = np.maximum(
        ss(1.1, 0.8, np.sqrt(((q - [0.088, 1.110, -0.010]) ** 2 / np.array([0.06, 0.055, 0.040]) ** 2).sum(1))),
        ss(1.1, 0.75, np.sqrt(((q - [0.080, 1.000, 0.045]) ** 2 / np.array([0.06, 0.080, 0.032]) ** 2).sum(1))),
    )
    A.paint(ear_ * (~A.isJ), "#f29a1c")
    A.paint(blob(v, (0, 0.965, 0.09), (0.055, 0.05, 0.06)) * 1.3, "#e88a1a", 0.8)
    A.paint(A.on("wing") * ss(0.1, -0.2, A.n[:, 0] * np.sign(v[:, 0])), "#e9e7e0", 0.9)
    A.paint(A.on("wing") * ss(-0.1, 0.2, A.n[:, 0] * np.sign(v[:, 0])), "#2b3743", 0.9)
    A.paint(A.on("foot"), "#26221f")
    bl = A.on("bill")
    A.paint(bl, "#17171a")
    A.paint(bl * A.isJ * ss(0.03, 0.05, A.j[:, 2]) * ss(0.170, 0.140, A.j[:, 2]), "#ee7a2a", 0.95)
    A.fur = np.where(bl | A.on("foot"), 0, 0.6)
    A.setfur(A.on("wing"), 0.22)
    A.setfur(A.hd & ~bl, 0.35)
    A.fur = A.smooth(A.fur, 1) * (~(bl | A.on("foot")))
    A.info["fur"] = 0.020
    A.gloss = np.where(bl, 0.7, 0.0)
    finish_face(A, mouth="#c9707a", rim="#0c0d0f", rimw=1.25)
    Z = A.zone
    Z("nose", "head", B.H.p((0, -0.01, 0.17)), 0.06)
    Z("head", "head", B.H.o, 0.12)
    Z("neck", "neck1", (0, 0.95, 0), 0.12)
    Z("chest", "chest", (0, 0.74, 0.04), 0.17)
    Z("belly", "belly", (0, 0.46, 0.08), 0.20)
    Z("belly", "pelvis", (0, 0.32, 0.06), 0.18)
    Z("back", "spine", (0, 0.6, -0.08), 0.17)
    Z("wing", "wingL", (0.22, 0.71, -0.01), 0.09, True)
    Z("wing", "wingTipL", (0.25, 0.50, -0.04), 0.09, True)
    Z("hind", "hfootL", (0.092, 0.04, 0.06), 0.09, True)
    Z("tail", "tail1", (0, 0.14, -0.20), 0.08)
    return A


def shoebill():
    A = Beast(
        "shoebill",
        fam="bird",
        grain=210,
        deep=0.55,
        edge=0.25,
        rough=0.6,
        lid="#7f8a90",
        iris="#e3dca0",
        iris2="#b9a860",
        irisSize=1.02,
        white="#8f9aa0",
        tongue="#c98a80",
        spec=0.5,
        clump=0.5,
        env=0.8,
        claw="#4a453c",
        sway=0.03,
    )
    A.bone("pelvis", "", (0, 0.74, -0.13))
    A.bone("spine", "pelvis", (0, 0.80, -0.03))
    A.bone("belly", "spine", (0, 0.72, 0.02))
    A.bone("chest", "spine", (0, 0.85, 0.08))
    A.bone("neck1", "chest", (0, 0.95, 0.15))
    A.bone("neck2", "neck1", (0, 1.08, 0.16))
    A.bone("head", "neck2", (0, 1.20, 0.17))
    b = lambda *a, **k: A.el("body", *a, **k)
    A.group("body", 0.05)
    b("spine", (0, 0.780, -0.02), (0.150, 0.165, 0.200), 0.09)
    b("chest", (0, 0.810, 0.09), (0.140, 0.160, 0.130), 0.09)
    b("pelvis", (0, 0.745, -0.17), (0.120, 0.120, 0.170), 0.09)
    b("belly", (0, 0.70, 0.02), (0.120, 0.110, 0.17), 0.08)
    A.rc("body", "chest", (0, 0.88, 0.10), (0, 1.03, 0.165), 0.100, 0.070, 0.08, bone2="neck1")
    A.rc("body", "neck1", (0, 1.02, 0.160), (0, 1.19, 0.150), 0.068, 0.074, 0.06, bone2="neck2")
    A.bone("wingL", "chest", (0.125, 0.90, 0.09), True)
    A.bone("wingTipL", "wingL", (0.150, 0.78, -0.15), True)
    A.group("wgL", 0.025, mirror=True)
    A.el("wgL", "wingL", (0.135, 0.810, -0.01), (0.045, 0.145, 0.175), 0.04, rot=rx(18), mirror=True, tag="wing")
    A.rc(
        "wgL",
        "wingTipL",
        (0.135, 0.790, -0.08),
        (0.075, 0.640, -0.390),
        0.090,
        0.030,
        0.04,
        sq=(0.42, 1, 1),
        mirror=True,
        tag="wing",
    )
    A.bone("tail1", "pelvis", (0, 0.70, -0.30))
    A.group("tl", 0.04)
    A.rc("tl", "tail1", (0, 0.71, -0.28), (0, 0.625, -0.43), 0.070, 0.040, 0.04, sq=(1, 0.5, 1))
    A.T = [(0, 0.70, -0.30), (0, 0.62, -0.44)]
    for n, p, q in (
        ("thighL", (0.070, 0.680, -0.05), "pelvis"),
        ("shinL", (0.085, 0.580, 0.03), "thighL"),
        ("hockL", (0.080, 0.330, -0.09), "shinL"),
        ("hfootL", (0.080, 0.040, -0.045), "hockL"),
    ):
        A.bone(n, q, p, True)
    A.group("hL", 0.035, mirror=True)
    l = lambda bn, p, q, r0, r1, **k: A.rc("hL", bn, p, q, r0, r1, 0.03, mirror=True, **k)
    l("thighL", (0.070, 0.690, -0.05), (0.085, 0.580, 0.03), 0.075, 0.052)
    l("shinL", (0.085, 0.580, 0.03), (0.080, 0.340, -0.088), 0.046, 0.021)
    A.el("hL", "hockL", (0.080, 0.330, -0.090), (0.026, 0.030, 0.026), 0.02, mirror=True, tag="leg")
    l("hockL", (0.080, 0.330, -0.09), (0.080, 0.045, -0.045), 0.0195, 0.0185, tag="leg")
    for a, L_ in ((-34, 0.13), (0, 0.165), (34, 0.13), (180, 0.09)):
        r = np.radians(a)
        l("hfootL", (0.080, 0.030, -0.04), (0.080 + np.sin(r) * L_, 0.013, -0.04 + np.cos(r) * L_), 0.0195, 0.0105, tag="leg")
        [
            A.extra(
                type="claw",
                bone="hfootL" if q > 0 else "hfootR",
                path=[
                    (q * (0.080 + np.sin(r) * L_), 0.013, -0.04 + np.cos(r) * L_),
                    (q * (0.080 + np.sin(r) * (L_ + 0.02)), 0.012, -0.04 + np.cos(r) * (L_ + 0.02)),
                    (q * (0.080 + np.sin(r) * (L_ + 0.032)), 0.003, -0.04 + np.cos(r) * (L_ + 0.032)),
                ],
                r0=0.008,
                r1=0.001,
            )
            for q in (1, -1)
        ]
    B = HeadB(A, (0, 1.265, 0.170), 10, 1.18, jp=(0, -0.040, 0.040), jo=13, shut=14.5, k=0.04, jk=0.014)
    B.el((0, 0.004, -0.01), (0.080, 0.078, 0.088))
    B.rc((0, -0.012, 0.060), (0, -0.020, 0.165), 0.062, 0.060, 0.03, sq=(1.02, 0.92, 1), tag="bill")
    B.rc((0, -0.020, 0.165), (0, -0.030, 0.262), 0.060, 0.040, 0.03, sq=(1.05, 0.85, 1), tag="bill")
    B.rc((0, 0.028, 0.07), (0, 0.012, 0.255), 0.018, 0.012, 0.03, tag="bill")
    B.rc((0, -0.026, 0.268), (0, -0.072, 0.300), 0.022, 0.007, 0.02, tag="bill")
    B.jrc((0, -0.012, 0.020), (0, -0.016, 0.130), 0.050, 0.052, 0.02, both=False, sq=(1.1, 0.62, 1), tag="bill")
    B.jrc((0, -0.016, 0.130), (0, -0.008, 0.215), 0.052, 0.034, 0.02, both=False, sq=(1.1, 0.62, 1), tag="bill")
    A.nosep = np.array((0, -0.01, 0.20)) * 1.18
    B.eye((0.0600, 0.022, 0.045), (0.72, 0.06, 0.70), 0.0205)
    B.tongue((0, 0.004, 0.05), (0.02, 0.005, 0.04))
    B.mouth((0, -0.045, 0.22))
    A.build((-0.28, -0.008, -0.50), (0.28, 1.48, 0.62), 0.0058, 30000, zoom=[(0.12, 0.56, 1.35, 1.0)])
    headmasks(A)
    v = A.v
    h = A.h
    A.topy = 0.86
    n1 = noise(v, 8, 3, 3) - 0.5
    bl = A.on("bill")
    lg = A.on("leg")
    A.base("#7f8b94")
    A.paint(ss(0.0, 0.3, n1), "#69757e", 0.6)
    w = A.on("wing")
    A.paint(w * ss(0.2, 0.8, np.sin((v[:, 1] * 0.55 - v[:, 2]) * 2 * np.pi / 0.055)), "#59646d", 0.55)
    A.paint(w * ss(-0.12, -0.34, v[:, 2]), "#3a434a", 0.85)
    A.paint(A.bw("tail1"), "#444d55", 0.7)
    A.paint(ss(0.12, 0.32, A.n[:, 2]) * blob(v, (0, 0.80, 0.18), (0.12, 0.18, 0.12)), "#929da5", 0.6)
    A.paint(blob(v, (0, 0.68, 0.02), (0.13, 0.06, 0.2)), "#a9b2b7", 0.7)
    A.paint(bl, "#c5a878")
    A.paint(bl * ss(0.52, 0.66, noise(v, 17, 6, 2)), "#8a6a48", 0.75)
    A.paint(bl * blob(h, (0, -0.07, 0.300), (0.03, 0.04, 0.03)), "#5a4632", 0.9)
    A.paint(bl * ss(0.0, 0.03, h[:, 1]) * ss(0.02, 0.0, np.abs(h[:, 0])), "#a58a62", 0.6)
    A.paint(lg, "#454b4f")
    A.fur = np.where(bl | lg, 0, 0.65)
    A.setfur(A.hd & ~bl, 0.30)
    A.setfur(blob(v, (0, 0.88, 0.16), (0.12, 0.14, 0.10)), 1.0)
    A.fur = A.smooth(A.fur, 1) * (~(bl | lg))
    A.info["fur"] = 0.034
    A.gloss = np.where(bl, 0.35, 0.0)
    finish_face(A, mouth="#b98a78", rim="#5a646a", rimw=1.2)
    A.strands(
        A.hd * (~bl) * blob(h, (0, 0.045, -0.075), (0.035, 0.035, 0.035)),
        70,
        0.085,
        lambda p, n: n * 0.5 + np.array([0, 0.45, -0.9]),
        "#6f7b84",
        width=0.0085,
        droop=0.25,
        jitter=0.14,
        seed=3,
    )
    Z = A.zone
    Z("nose", "head", B.H.p(np.array((0, -0.02, 0.17)) * 1.18), 0.10)
    Z("head", "head", B.H.o, 0.10)
    Z("neck", "neck1", (0, 1.02, 0.16), 0.09)
    Z("neck", "neck2", (0, 1.12, 0.155), 0.08)
    Z("chest", "chest", (0, 0.84, 0.13), 0.14)
    Z("belly", "belly", (0, 0.72, 0.02), 0.14)
    Z("back", "spine", (0, 0.86, -0.05), 0.13)
    Z("back", "pelvis", (0, 0.78, -0.20), 0.14)
    Z("wing", "wingL", (0.135, 0.81, -0.01), 0.13, True)
    Z("wing", "wingTipL", (0.10, 0.70, -0.27), 0.11, True)
    Z("hind", "shinL", (0.083, 0.46, -0.03), 0.06, True)
    Z("hind", "hockL", (0.080, 0.18, -0.07), 0.055, True)
    Z("hind", "hfootL", (0.080, 0.03, 0.02), 0.09, True)
    Z("tail", "tail1", (0, 0.66, -0.37), 0.09)
    return A


MAKE = dict(
    dolphin=dolphin,
    orca=orca,
    humpback=humpback,
    whaleshark=whaleshark,
    clownfish=clownfish,
    manta=manta,
    turtle=turtle,
    octopus=octopus,
    penguin=penguin,
    shoebill=shoebill,
)


def bird(n):
    if n.startswith("wing"):
        return (0, -0.8, -0.6) if n[4:5] != "T" else (0, -0.7, -0.7)
    if n in ("head", "jaw"):
        return (0, 0, -1)
    if n == "tail1":
        return (0, -0.6, -0.8)
    return (0, -1, -0.15)


def finished(n):
    """adds what every one of these animals shares: touch zones and the way the hair lies"""
    A = MAKE[n]()
    return A, flow(A, bird if A.info["fam"] == "bird" else seadirs)


ANIMALS = {n: (lambda n=n: finished(n)) for n in MAKE}

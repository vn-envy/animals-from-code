"""Horse, zebra, okapi, giraffe, sheep and pig."""

from kit import *


def equid(
    name, neck, head, hp, hs=1.0, legs=None, tors=None, earp=None, tailT=None, muz=1.0, box=None, tris=26000, extra=None, **look
):
    A = Beast(name, **look)
    t = dict(
        pel=(0.86, -0.40),
        sp=(0.88, -0.14),
        be=(0.72, -0.04),
        ch=(0.88, 0.14),
        chest=(0.80, 0.22, 0.168, 0.225, 0.23),
        mid=(0.82, -0.05, 0.182, 0.198, 0.29),
        bel=(0.765, -0.12, 0.160, 0.160, 0.25),
        hip=(0.86, -0.40, 0.168, 0.172, 0.22),
        top=(0.985, -0.44, 1.0, 0.22, 0.05, 0.055),
        wit=(1.02, 0.24),
        br=(0.74, 0.40),
    )
    t.update(tors or {})
    spine(A, t["pel"], t["sp"], t["be"], t["ch"], neck[0][:2], neck[1][:2], head[:2])
    b = lambda *a, **k: A.el("body", *a, **k)
    A.group("body", 0.05)
    c = t["chest"]
    b("chest", (0, c[0], c[1]), c[2:], 0.09)
    c = t["mid"]
    b("spine", (0, c[0], c[1]), c[2:], 0.11)
    c = t["bel"]
    b("belly", (0, c[0], c[1]), c[2:], 0.09)
    c = t["hip"]
    b("pelvis", (0, c[0], c[1]), c[2:], 0.09)
    b("pelvis", (0.075, c[0] + 0.02, c[1] - 0.10), (0.085, 0.14, 0.12), 0.07, mirror=True)
    q = t["top"]
    A.rc("body", "pelvis", (0, q[0], q[1]), (0, q[2], q[3]), q[4], q[5], 0.08, bone2="chest")
    b("chest", (0, *t["wit"]), (0.035, 0.05, 0.12), 0.07)
    b("chest", (0.050, t["br"][0] + 0.02, t["br"][1] - 0.035), (0.072, 0.12, 0.075), 0.07, mirror=True)
    b("chest", (0.105, c[0] * 0 + t["chest"][0] + 0.03, 0.30), (0.055, 0.17, 0.095), 0.06, mirror=True)
    n = neck  # list of (y,z,r)
    A.rc(
        "body",
        "chest",
        (0, n[0][0] - 0.06, n[0][1] - 0.05),
        (0, n[1][0], n[1][1]),
        n[0][2],
        n[1][2],
        0.09,
        sq=(0.60, 1, 1),
        bone2="neck1",
    )
    A.rc(
        "body",
        "neck1",
        (0, n[1][0] - 0.03, n[1][1] - 0.02),
        (0, n[2][0], n[2][1]),
        n[1][2],
        n[2][2],
        0.08,
        sq=(0.66, 1, 1),
        bone2="neck2",
    )
    L = dict(
        S=(0.118, 0.78, 0.36),
        E=(0.112, 0.60, 0.275),
        W=(0.098, 0.345, 0.325),
        F=(0.096, 0.12, 0.320),
        fr=(0.088, 0.060, 0.041, 0.030, 0.027),
        HP=(0.10, 0.88, -0.44),
        K=(0.130, 0.64, -0.31),
        HK=(0.104, 0.405, -0.565),
        HF=(0.098, 0.125, -0.525),
        hr=(0.108, 0.066, 0.036, 0.029),
        th=(0.088, 0.19, 0.17),
        fs=1.0,
        foot=hoof,
    )
    L.update(legs or {})
    front(A, L["S"], L["E"], L["W"], L["F"], L["fr"], L["foot"], s=L["fs"])
    hind(A, L["HP"], L["K"], L["HK"], L["HF"], L["hr"], L["foot"], th=L["th"], s=L["fs"])
    T = tailT or [(0, 0.955, -0.61), (0, 0.88, -0.70), (0, 0.76, -0.735), (0, 0.64, -0.745), (0, 0.53, -0.745)]
    tail(A, T, [0.030, 0.026, 0.022, 0.018, 0.012])
    B = HeadB(A, (0, head[2], head[3]), hp, hs, jp=(0, -0.055, 0.015), jo=14, shut=17.5, k=0.045, jk=0.02)
    B.el((0, 0.004, 0.0), (0.070, 0.076, 0.088))
    B.el((0, 0.030, 0.06), (0.060, 0.045, 0.095))
    B.rc((0, 0.012, 0.09), (0, -0.004, 0.295), 0.060, 0.040, sq=(0.92, 1, 1))
    B.el((0, -0.014, 0.335), (0.046 * muz, 0.044, 0.050), 0.03, tag="muzzle")
    B.el((0.028, -0.004, 0.362), (0.021 * muz, 0.024, 0.022), 0.018, mirror=True, tag="muzzle")
    B.el((0.043, -0.048, 0.045), (0.030, 0.070, 0.080), 0.04, mirror=True)
    B.el((0.052, 0.032, 0.080), (0.022, 0.020, 0.040), 0.025, mirror=True)
    B.nostril((0.0325 * muz, 0.004, 0.380), (0.0095, 0.014, 0.018), ry(25) @ rz(-24))
    B.jrc((0.028, -0.040, 0.02), (0.013, -0.036, 0.24), 0.034, 0.024, 0.03)
    B.jel((0, -0.036, 0.285), (0.034 * muz, 0.024, 0.046), 0.03, tag="chin")
    B.jel((0, -0.044, 0.14), (0.032, 0.024, 0.12), 0.03)
    B.cheek((0, -0.048, 0.075), (0.048, 0.042, 0.065))
    e = earp or dict(o=(0.046, 0.072, -0.030), R=rz(-10) @ ry(24), l=0.062, w=0.028)
    B.ear(
        e["o"],
        e["R"],
        [
            ("earL", (0, e["l"] * 0.75, 0), (e["w"], e["l"], e["w"] * 0.62)),
            ("earL", (0, e["l"] * 1.35, -0.002), (e["w"] * 0.55, e["l"] * 0.55, e["w"] * 0.36)),
        ],
        inner=[((0, e["l"] * 0.92, e["w"] * 0.62), (e["w"] * 0.66, e["l"] * 0.86, e["w"] * 0.66))],
        k=0.025,
    )
    B.eye((0.0565, 0.018, 0.0885), (0.86, 0.08, 0.50), 0.0235)
    B.tongue((0, -0.012, 0.19), (0.020, 0.008, 0.095))
    B.mouth((0, -0.040, 0.335))
    A.nosep = np.array((0, -0.01, 0.35)) * hs
    if extra:
        extra(A, B)
    A.build(*box[0], 0.0068, tris, zoom=box[1])
    headmasks(A)
    return A


def hoof_finish(A, nose, muzzle_h=(0.27, 0.35), hoofc="#2b231e", mouth="#8f4a4c", **k):
    h = A.h
    if nose:
        A.paint(A.hd * ss(muzzle_h[0], muzzle_h[1], h[:, 2]), nose)
    A.paint(A.on("hoof") * ss(0.075, 0.055, A.v[:, 1]), hoofc)
    A.fur *= 1 - A.on("hoof") * ss(0.085, 0.06, A.v[:, 1])
    d = np.minimum(np.linalg.norm(A.v - A_nos(A), axis=1), np.linalg.norm(A.v - A_nos(A) * [-1, 1, 1], axis=1))
    A.paint(ss(0.022, 0.011, d), "#120c0b", 0.95)
    A.fur *= 1 - ss(0.035, 0.018, d)
    A.fur *= 1 - 0.75 * A.hd * ss(0.24, 0.33, h[:, 2])
    finish_face(A, mouth=mouth, rimw=1.30, **k)
    A.gloss = np.maximum(A.gloss, ss(0.03, 0.012, d) * 0.5)


def A_nos(A):
    return next(np.array(p["c"]) for p in A.P if p["group"] == A.gidx["nosL"])


def mane(
    A, top, n, ln, col, w=0.0055, spread=0.030, dirv=(0.35, -0.9, -0.05), droop=0.5, forelock=True, up=False, seed=3, side=1, **k
):
    v = A.v
    ax = np.abs(v[:, 0])
    nk = (A.bw("neck1", "neck2") > 0.35) | (A.hd & (A.h[:, 2] < -0.0))
    m = nk * ss(spread, spread * 0.4, ax) * (A.n[:, 1] > 0.12) * (~A.isE)
    if up:
        A.strands(m, n, ln, lambda p, q: q * 0.9 + np.array([0, 0.35, -0.12]), col, width=w, droop=0.02, seed=seed, **k)
    else:
        A.strands(
            m,
            n,
            ln,
            lambda p, q: q * 0.5 + np.array([dirv[0] * side, dirv[1], dirv[2]]),
            col,
            width=w,
            droop=droop,
            seed=seed,
            **k,
        )
    if forelock:
        A.strands(
            A.hd * blob(A.h, (0, 0.085, 0.0), (0.025, 0.04, 0.04)),
            max(60, n // 9),
            ln * 0.72 if np.isscalar(ln) else ln * 0.72,
            lambda p, q: q * 0.35 + A.H.R[:, 2] * 0.9 + np.array([0, -0.2, 0]),
            col,
            width=w,
            droop=0.3,
            seed=seed + 9,
            jitter=0.16,
        )


def tailhair(A, n, ln, col, w=0.0055, frm=0, droop=0.5, seed=7):
    m = A.bw(*[f"tail{i+1}" for i in range(frm, len(A.T) - 1)])
    A.strands(
        np.clip(m, 0, 1) * (m > 0.5),
        n,
        ln,
        lambda p, q: q * 0.32 + np.array([0, -1, -0.12]),
        col,
        width=w,
        droop=droop,
        seed=seed,
        jitter=0.10,
    )


def horse():
    A = equid(
        "horse",
        [(0.97, 0.38, 0.165), (1.18, 0.555, 0.118), (1.385, 0.665, 0.088)],
        (1.36, 0.645, 1.415, 0.715),
        40,
        1.13,
        box=(((-0.32, -0.012, -0.86), (0.32, 1.66, 1.16)), [(0.52, 1.14, 1.6, 0.9)]),
        grain=560,
        clump=0.12,
        deep=0.62,
        edge=0.2,
        rough=0.62,
        lid="#2b1a12",
        lash=0.8,
        iris="#4a2814",
        iris2="#1b0e07",
        pupil="wide",
        tongue="#d9868b",
        spec=0.9,
        sway=0.05,
        env=0.8,
    )
    v = A.v
    h = A.h
    A.base("#74452a")
    A.paint(ss(0.80, 1.02, v[:, 1]) * (~A.hd), "#6a3619", 0.6)
    A.paint(blob(v, (0, 0.60, -0.05), (0.16, 0.10, 0.4)) * 1.3, "#9a5f35", 0.7)
    A.paint(ss(0.42, 0.30, v[:, 1]) * (~A.on("hoof")), "#1c1310", 1)
    A.paint(ss(0.60, 0.40, v[:, 1]) * 0.5, "#2a1a12")
    A.paint(A.hd * blob(h, (0, 0.062, 0.075), (0.020, 0.05, 0.030)) * 1.8, "#f2ece2")
    A.paint(
        A.hd * ss(0.014, 0.008, np.abs(h[:, 0])) * (h[:, 1] > 0) * ss(0.09, 0.11, h[:, 2]) * ss(0.33, 0.29, h[:, 2]),
        "#f2ece2",
        0.95,
    )
    A.paint((v[:, 1] < 0.215) * (v[:, 2] < 0) * (v[:, 0] > 0) * (v[:, 1] > 0.085), "#efe8dc", 0.95)
    A.paint(A.isE * (~A.inner), "#5a2f17", 0.7)
    A.paint(A.inner, "#3b241a", 0.8)
    A.fur = np.full(A.N, 0.5)
    A.setfur(A.hd, 0.32)
    A.setfur(ss(0.40, 0.15, v[:, 1]), 0.55)
    A.info["fur"] = 0.010
    hoof_finish(A, "#2a1c17", (0.25, 0.36))
    mane(A, 1, 900, 0.17, "#17100d", droop=0.35, colj=0.35)
    tailhair(A, 620, 0.34, "#17100d", droop=0.25)
    return A


def zebra():
    A = equid(
        "zebra",
        [(0.94, 0.37, 0.165), (1.12, 0.53, 0.125), (1.30, 0.64, 0.098)],
        (1.275, 0.62, 1.325, 0.69),
        42,
        1.14,
        earp=dict(o=(0.046, 0.072, -0.030), R=rz(-14) @ ry(24), l=0.074, w=0.034),
        box=(((-0.32, -0.012, -0.86), (0.32, 1.62, 1.12)), [(0.50, 1.12, 1.5, 0.85)]),
        tris=32000,
        grain=560,
        clump=0.12,
        deep=0.78,
        edge=0.10,
        rough=0.75,
        lid="#1d1714",
        lash=0.8,
        iris="#3d2415",
        iris2="#170c07",
        pupil="wide",
        tongue="#c98a8c",
        second="#17130f",
        spec=0.5,
    )
    v = A.v
    h = A.h
    w = noise(v, 2.6, 5, 2) - 0.5
    A.base("#efe9dd")
    A.paint(ss(0.45, 0.1, v[:, 1]), "#e6dccb", 0.4)
    # one direction field, bending from upright on the shoulder to level on the rump and legs
    ax = np.abs(v[:, 0])
    z = v[:, 2]
    y = v[:, 1]
    s1 = np.sin((z * 1.0 + 0.10 * (y - 0.8) + w * 0.10) * 2 * np.pi / 0.088)
    th = ss(-0.12, -0.46, z)
    px = (z + 0.36,)
    u = y * 1.0 + 0.75 * z + w * 0.06
    s2 = np.sin(u * 2 * np.pi / 0.120)
    body = s1 * (1 - th) + s2 * th
    nk = A.bw("neck1", "neck2")
    na = np.array([0, 0.80, 0.60])
    s3 = np.sin(((v @ na) + w * 0.05) * 2 * np.pi / 0.090)
    body = body * (1 - nk) + s3 * nk
    lf = (z > 0) * ss(0.66, 0.56, y)
    lh = (z <= 0) * ss(0.62, 0.50, y)
    l = np.maximum(lf, lh)
    s4 = np.sin((y + 0.10 * np.abs(z - np.where(z > 0, 0.31, -0.5)) + w * 0.04) * 2 * np.pi / 0.066)
    st = body * (1 - l) + s4 * l
    p = ss(-0.10, 0.35, st)
    hs = np.sin((np.abs(h[:, 0]) * 0.95 + 0.30 * h[:, 1] + w * 0.02) * 2 * np.pi / 0.0215)
    ck = np.sin((h[:, 2] * 0.85 - 0.55 * h[:, 1] + w * 0.03) * 2 * np.pi / 0.036)
    t = ss(0.018, 0.040, np.abs(h[:, 0]) - 0.0)
    hd = np.where(h[:, 1] > 0.028, hs, ck)
    p = np.where(A.hd, ss(-0.10, 0.35, hd) * ss(0.31, 0.25, h[:, 2]), p)
    p = np.where(A.isE, ss(0.0, 0.4, np.sin((v[:, 1]) * 2 * np.pi / 0.075)), p)
    p = np.where(A.on("tail"), ss(0.1, 0.5, np.sin(y * 2 * np.pi / 0.055)), p)
    p *= 1 - ss(0.62, 0.585, y) * ss(0.09, 0.05, ax) * (~A.on("hoof")) * (np.abs(z) < 0.30)
    A.pat = np.clip(p, 0, 1)
    A.paint(A.inner, "#4a3a30", 0.7)
    A.pat *= 1 - A.inner
    A.fur = np.full(A.N, 0.5)
    A.setfur(A.hd, 0.32)
    A.info["fur"] = 0.011
    A.pat *= 1 - A.hd * ss(0.25, 0.31, h[:, 2])
    A.pat *= 1 - A.on("hoof") * 1.0
    hoof_finish(A, "#1c1614", (0.25, 0.32))
    A.cc = C("#efe9dd") * (1 - p[:, None]) + C("#17130f") * p[:, None]
    mane(A, 1, 1500, 0.105, A.cc, w=0.0058, spread=0.026, up=True, forelock=False, jitter=0.06, lenj=0.12, colj=0.08)
    tailhair(A, 240, 0.17, "#17120f", frm=2, droop=0.2)
    return A


def okapi():
    def oss(A, B):
        B.A.extra(
            type="horn",
            bone="head",
            path=[
                B.H.p(np.array(p) * B.s).tolist() for p in [(0.034, 0.066, 0.012), (0.039, 0.095, 0.000), (0.042, 0.118, -0.012)]
            ],
            r0=0.013,
            r1=0.007,
            c0="#5a4334",
            c1="#2a1c15",
            rough=0.9,
            mirror=True,
        )

    A = equid(
        "okapi",
        [(1.00, 0.36, 0.160), (1.22, 0.50, 0.112), (1.43, 0.60, 0.082)],
        (1.41, 0.585, 1.462, 0.65),
        36,
        1.12,
        tors=dict(
            top=(0.93, -0.44, 1.03, 0.22, 0.05, 0.055),
            wit=(1.05, 0.24),
            hip=(0.82, -0.40, 0.162, 0.172, 0.21),
            chest=(0.82, 0.24, 0.158, 0.225, 0.22),
        ),
        earp=dict(o=(0.054, 0.055, -0.034), R=rz(-52) @ ry(18), l=0.092, w=0.046),
        legs=dict(foot=cloven, fs=1.12, fr=(0.086, 0.058, 0.040, 0.031, 0.029)),
        tailT=[(0, 0.91, -0.60), (0, 0.84, -0.67), (0, 0.74, -0.69), (0, 0.65, -0.695), (0, 0.57, -0.695)],
        box=(((-0.36, -0.012, -0.82), (0.36, 1.70, 1.10)), [(0.46, 1.08, 1.5, 0.95)]),
        tris=30000,
        extra=oss,
        muz=0.95,
        grain=560,
        clump=0.12,
        deep=0.60,
        edge=0.10,
        rough=0.6,
        lid="#3a2a24",
        lash=1.0,
        iris="#33200f",
        iris2="#120a05",
        pupil="wide",
        tongue="#4a4a66",
        second="#efe8da",
        spec=1.0,
        env=0.8,
    )
    v = A.v
    h = A.h
    w = noise(v, 4, 5, 2) - 0.5
    y = v[:, 1]
    z = v[:, 2]
    ax = np.abs(v[:, 0])
    A.base("#3f211a")
    A.paint(ss(0.85, 1.05, y) * (~A.hd), "#331813", 0.6)
    A.paint(blob(v, (0, 0.90, 0.40), (0.2, 0.2, 0.2)), "#52291c", 0.6)
    A.paint(A.hd, "#c9bba8")
    A.paint(A.hd * blob(h, (0, 0.05, 0.10), (0.05, 0.05, 0.13)), "#5a3a2e", 0.85)
    A.paint(A.hd * blob(h, (0, 0.07, -0.02), (0.05, 0.05, 0.06)) * 1.4, "#4a2a20", 0.9)
    A.paint(A.isE * (~A.inner), "#43231a", 0.95)
    A.paint(A.inner, "#8a7060", 0.9)
    # zebra-like bars on the haunch and upper legs, white stockings below
    hl = (z < -0.18) * ss(0.86, 0.74, y) * ss(0.30, 0.36, y) * ss(0.05, 0.09, ax)
    fl = (z > 0) * ss(0.62, 0.56, y) * ss(0.34, 0.40, y)
    s = np.sin((y + 0.28 * (z + 0.45) + w * 0.045) * 2 * np.pi / 0.062)
    A.pat = np.clip(ss(0.0, 0.45, s) * np.maximum(hl * (v[:, 2] < -0.25 + 0.30 * ss(0.9, 0.5, y)), fl), 0, 1)
    A.paint(ss(0.335, 0.315, y) * ss(0.10, 0.13, y), "#ece4d6", 0.95)
    A.paint((z > 0) * blob(v * [0, 1, 0], (0, 0.335, 0), (1, 0.028, 1)), "#33201a", 0.9)
    A.paint(ss(0.150, 0.125, y) * (~A.on("hoof")), "#33201a", 0.9)
    A.fur = np.full(A.N, 0.5)
    A.setfur(A.hd, 0.34)
    A.info["fur"] = 0.010
    A.pat *= 1 - A.on("hoof") * 1.0
    hoof_finish(A, "#3a2c28", (0.26, 0.34))
    tailhair(A, 110, 0.12, "#2a1712", frm=2, droop=0.2)
    return A


def giraffe():
    def oss(A, B):
        B.A.extra(
            type="horn",
            bone="head",
            path=[
                B.H.p(np.array(p) * B.s).tolist()
                for p in [(0.036, 0.060, -0.018), (0.042, 0.098, -0.040), (0.045, 0.128, -0.056)]
            ],
            r0=0.015,
            r1=0.0135,
            c0="#b98a52",
            c1="#1f1510",
            rough=0.95,
            mirror=True,
        )
        B.el((0, 0.058, 0.075), (0.026, 0.026, 0.045), 0.03)

    A = equid(
        "giraffe",
        [(0.86, 0.26, 0.150), (1.18, 0.42, 0.092), (1.52, 0.555, 0.066)],
        (1.50, 0.545, 1.55, 0.60),
        26,
        0.92,
        tors=dict(
            pel=(0.70, -0.32),
            sp=(0.74, -0.10),
            be=(0.62, -0.02),
            ch=(0.77, 0.12),
            chest=(0.71, 0.19, 0.135, 0.190, 0.18),
            mid=(0.695, -0.05, 0.138, 0.150, 0.22),
            bel=(0.65, -0.10, 0.128, 0.125, 0.19),
            hip=(0.69, -0.32, 0.130, 0.140, 0.165),
            top=(0.78, -0.36, 0.90, 0.16, 0.040, 0.055),
            wit=(0.905, 0.17),
            br=(0.68, 0.30),
        ),
        legs=dict(
            S=(0.095, 0.68, 0.27),
            E=(0.092, 0.535, 0.21),
            W=(0.082, 0.305, 0.245),
            F=(0.080, 0.085, 0.240),
            fr=(0.072, 0.050, 0.036, 0.028, 0.025),
            HP=(0.082, 0.72, -0.35),
            K=(0.105, 0.55, -0.245),
            HK=(0.086, 0.315, -0.42),
            HF=(0.082, 0.085, -0.385),
            hr=(0.085, 0.055, 0.032, 0.027),
            th=(0.072, 0.15, 0.13),
            foot=cloven,
            fs=1.0,
        ),
        earp=dict(o=(0.052, 0.050, -0.035), R=rz(-66) @ ry(10), l=0.062, w=0.027),
        tailT=[(0, 0.76, -0.47), (0, 0.69, -0.53), (0, 0.58, -0.55), (0, 0.48, -0.555), (0, 0.40, -0.555)],
        box=(((-0.28, -0.012, -0.68), (0.28, 1.76, 0.98)), [(0.36, 1.0, 1.35, 1.0)]),
        tris=34000,
        extra=oss,
        muz=0.92,
        grain=620,
        clump=0.12,
        deep=0.72,
        edge=0.07,
        rough=0.75,
        lid="#5a4028",
        lash=1.35,
        iris="#3a2413",
        iris2="#150b06",
        pupil="wide",
        tongue="#4d4658",
        second="#8a4a1f",
        spec=0.6,
    )
    v = A.v
    h = A.h
    y = v[:, 1]
    A.base("#ecd9b0")
    A.paint(ss(0.40, 0.12, y), "#efe2c4", 0.8)
    m = (~A.hd) & (~A.isE) & (y > 0.20) & (~A.on("tail"))
    cell = np.where(y > 1.0, 0.088, np.where(y < 0.50, 0.070, 0.112))
    cell = np.where(A.bw("neck1", "neck2") > 0.5, 0.092, cell)
    I = poisson(v, cell, 4, m)
    d, j = cKDTree(v[I]).query(v + (noise(v, 13, 2, 2)[:, None] - 0.5) * 0.030, k=2)
    edge = d[:, 1] - d[:, 0]
    p = ss(0.010, 0.021, edge) * m
    p *= ss(0.24, 0.36, y) * (1 - ss(0.5, 0.62, -A.n[:, 1]) * ss(0.62, 0.55, y) * 0)
    A.pat = np.clip(p, 0, 1)
    cv = np.random.default_rng(3).random(len(I))[j[:, 0]]
    A.paint(A.hd * ss(0.14, 0.05, np.abs(h[:, 1] - 0.03)) * ss(0.30, 0.10, h[:, 2]), "#d9b57c", 0.6)
    A.paint(A.hd * blob(np.abs(h) * [1, 0, 1] + h * [0, 1, 0], (0.045, -0.03, 0.03), (0.03, 0.05, 0.05)), "#b0763a", 0.7)
    A.paint(A.inner, "#f2e6cc", 0.9)
    A.paint(A.isE * (~A.inner), "#cfa468", 0.7)
    A.fur = np.full(A.N, 0.5)
    A.setfur(A.hd, 0.32)
    A.info["fur"] = 0.009
    hoof_finish(A, "#a98e70", (0.24, 0.36), hoofc="#4a3a2c")
    mane(A, 1, 900, 0.045, "#7a3f1c", w=0.0055, spread=0.020, up=True, forelock=False, jitter=0.08, lenj=0.2)
    tailhair(A, 180, 0.18, "#1b120d", frm=2, droop=0.15)
    return A


def sheep():
    A = Beast(
        "sheep",
        grain=250,
        deep=0.56,
        edge=0.3,
        rough=0.95,
        lid="#1b1615",
        lash=0.7,
        iris="#c29a3e",
        iris2="#7a5a1e",
        pupil="wide",
        tongue="#c98a8c",
        spec=0.12,
        shells=1.15,
    )
    spine(A, (0.66, -0.34), (0.68, -0.12), (0.56, -0.02), (0.68, 0.12), (0.72, 0.30), (0.80, 0.42), (0.90, 0.50))
    b = lambda *a, **k: A.el("body", *a, **k)
    A.group("body", 0.05)
    b("chest", (0, 0.625, 0.17), (0.205, 0.215, 0.22), 0.09)
    b("spine", (0, 0.64, -0.08), (0.230, 0.225, 0.28), 0.10)
    b("belly", (0, 0.575, -0.10), (0.205, 0.175, 0.26), 0.09)
    b("pelvis", (0, 0.635, -0.34), (0.205, 0.205, 0.21), 0.09)
    b("chest", (0, 0.62, 0.33), (0.15, 0.17, 0.12), 0.08)
    A.rc("body", "chest", (0, 0.69, 0.25), (0, 0.86, 0.44), 0.165, 0.118, 0.09, bone2="neck1")
    A.rc("body", "neck1", (0, 0.82, 0.40), (0, 0.92, 0.49), 0.120, 0.095, 0.08, bone2="neck2")
    # lumpy fleece
    rg = np.random.default_rng(5)
    for i in range(150):
        u = rg.uniform(-1, 1)
        a = rg.uniform(0, 2 * np.pi)
        z = -0.36 + 0.62 * (u * 0.5 + 0.5) + rg.normal() * 0.02
        r = np.interp(z, [-0.55, -0.34, -0.08, 0.17, 0.33], [0.10, 0.20, 0.225, 0.205, 0.15])
        b(
            "spine" if -0.24 < z < 0.05 else "pelvis" if z < 0 else "chest",
            (np.cos(a) * r * 1.0, 0.625 + np.sin(a) * r * 0.98, z),
            (0.036 + rg.random() * 0.016,) * 3,
            0.028,
        )
    front(
        A,
        (0.115, 0.56, 0.27),
        (0.112, 0.42, 0.215),
        (0.102, 0.235, 0.245),
        (0.100, 0.085, 0.242),
        (0.075, 0.050, 0.032, 0.027, 0.026),
        cloven,
        s=0.98,
    )
    hind(
        A,
        (0.105, 0.60, -0.36),
        (0.125, 0.43, -0.27),
        (0.105, 0.265, -0.43),
        (0.102, 0.085, -0.40),
        (0.095, 0.055, 0.030, 0.027),
        cloven,
        th=(0.09, 0.13, 0.13),
        s=0.98,
    )
    tail(A, [(0, 0.72, -0.52), (0, 0.64, -0.58), (0, 0.55, -0.59)], [0.040, 0.040, 0.030])
    B = HeadB(A, (0, 0.955, 0.565), 32, 1.12, jp=(0, -0.045, 0.015), jo=14, shut=17.5, k=0.045, jk=0.02)
    B.el((0, 0.008, 0.0), (0.070, 0.070, 0.080))
    B.el((0, 0.030, 0.055), (0.056, 0.042, 0.08))
    B.rc((0, 0.012, 0.08), (0, -0.008, 0.225), 0.054, 0.036, sq=(0.95, 1, 1))
    B.el((0, -0.014, 0.250), (0.040, 0.036, 0.036), 0.03, tag="muzzle")
    B.el((0.040, -0.036, 0.04), (0.028, 0.052, 0.06), 0.04, mirror=True)
    B.nostril((0.018, 0.002, 0.283), (0.006, 0.0095, 0.012), ry(20) @ rz(-40))
    B.jrc((0.026, -0.032, 0.02), (0.012, -0.030, 0.18), 0.028, 0.020)
    B.jel((0, -0.030, 0.205), (0.030, 0.020, 0.034))
    B.jel((0, -0.036, 0.10), (0.03, 0.02, 0.08), 0.03)
    B.cheek((0, -0.04, 0.05), (0.045, 0.036, 0.05))
    B.ear(
        (0.056, 0.030, -0.025),
        rz(-92) @ ry(14),
        [("earL", (0, 0.050, 0), (0.027, 0.062, 0.013))],
        inner=[((0, 0.054, 0.013), (0.019, 0.048, 0.012))],
        k=0.02,
    )
    B.eye((0.0535, 0.018, 0.066), (0.86, 0.08, 0.50), 0.0200)
    B.tongue((0, -0.010, 0.14), (0.018, 0.007, 0.065))
    B.mouth((0, -0.036, 0.245))
    A.nosep = np.array((0, -0.01, 0.26)) * 1.12
    A.build((-0.32, -0.012, -0.68), (0.32, 1.16, 0.92), 0.0068, 28000, zoom=[(0.42, 0.92, 1.7)])
    headmasks(A)
    v = A.v
    h = A.h
    bod = (~A.hd) & (~A.isE)
    legs = ss(0.40, 0.33, v[:, 1])
    A.base("#e2d6bf")
    n1 = noise(v, 5, 3, 3) - 0.5
    A.shade(ss(0.0, 0.3, n1), 0.93)
    A.paint(ss(0.42, 0.30, v[:, 1]), "#c9b795", 0.35)
    cap = (
        A.hd
        * ss(0.022, -0.02, h[:, 2] - 0.45 * np.maximum(h[:, 1] - 0.03, -0.03))
        * ss(0.062, 0.045, np.abs(h[:, 0]) - 0.6 * np.maximum(h[:, 1], 0))
    )
    A.paint(A.hd * (1 - cap), "#1f1a18")
    A.paint(A.isE, "#1f1a18")
    A.paint(A.inner, "#4a3732", 0.8)
    A.paint(legs, "#1f1a18")
    A.fur = np.where(bod, 0.95, 0.14)
    A.setfur(cap, 0.62)
    A.setfur(legs, 0.10)
    A.fur = A.smooth(A.fur, 2)
    A.paint(ss(0.075, 0.055, A.eyeD), "#1f1a18")
    A.fur *= 0.10 + 0.90 * ss(0.045, 0.085, A.eyeD)
    A.info["fur"] = 0.058
    hoof_finish(A, "#171312", (0.20, 0.30), hoofc="#15110f")
    A.topy = 0.76
    return A


def pig():
    A = Beast(
        "pig",
        hide=1.6,
        grain=420,
        deep=0.97,
        clump=0.08,
        edge=0.3,
        rough=0.72,
        lid="#d99a8c",
        lash=0.55,
        iris="#6b4526",
        iris2="#2c190c",
        white="#cbb7a4",
        tongue="#d9787f",
        spec=0.4,
        env=0.7,
    )
    spine(A, (0.52, -0.40), (0.54, -0.14), (0.42, -0.02), (0.54, 0.14), (0.55, 0.32), None, (0.57, 0.46))
    b = lambda *a, **k: A.el("body", *a, **k)
    A.group("body", 0.05)
    b("chest", (0, 0.47, 0.18), (0.215, 0.225, 0.24), 0.09)
    b("spine", (0, 0.48, -0.08), (0.225, 0.235, 0.30), 0.11)
    b("belly", (0, 0.40, -0.08), (0.205, 0.175, 0.30), 0.09)
    b("pelvis", (0, 0.49, -0.40), (0.205, 0.215, 0.24), 0.09)
    A.rc("body", "pelvis", (0, 0.62, -0.42), (0, 0.64, 0.22), 0.075, 0.08, 0.09, bone2="chest")
    A.rc("body", "chest", (0, 0.51, 0.26), (0, 0.555, 0.50), 0.200, 0.165, 0.10, bone2="neck1")
    b("neck1", (0, 0.42, 0.42), (0.13, 0.11, 0.13), 0.08)
    front(
        A,
        (0.125, 0.42, 0.28),
        (0.125, 0.30, 0.235),
        (0.118, 0.165, 0.265),
        (0.116, 0.075, 0.265),
        (0.088, 0.062, 0.044, 0.039, 0.037),
        cloven,
        s=1.08,
    )
    hind(
        A,
        (0.12, 0.48, -0.42),
        (0.140, 0.32, -0.33),
        (0.120, 0.190, -0.49),
        (0.118, 0.075, -0.465),
        (0.115, 0.068, 0.042, 0.038),
        cloven,
        th=(0.10, 0.16, 0.16),
        s=1.08,
    )
    T = [
        (0, 0.60, -0.62),
        (0.0, 0.635, -0.675),
        (0.035, 0.665, -0.690),
        (0.045, 0.635, -0.715),
        (0.010, 0.605, -0.725),
        (-0.025, 0.625, -0.745),
        (-0.015, 0.665, -0.760),
    ]
    tail(A, T, [0.022, 0.018, 0.016, 0.015, 0.014, 0.013, 0.009], k=0.03)
    B = HeadB(A, (0, 0.605, 0.555), 12, 1.0, jp=(0, -0.080, 0.03), jo=15, shut=18.5, k=0.05, jk=0.02)
    B.el((0, 0.0, 0.0), (0.140, 0.130, 0.135))
    B.el((0, 0.045, 0.05), (0.095, 0.070, 0.09))
    B.rc((0, -0.012, 0.10), (0, -0.026, 0.225), 0.088, 0.060, sq=(1, 0.95, 1))
    B.el((0.075, -0.060, 0.035), (0.060, 0.068, 0.085), 0.05, mirror=True)
    A.group("disc", 0.012)
    A.rc(
        "disc",
        "head",
        B.H.p((0, -0.020, 0.245)),
        B.H.p((0, -0.018, 0.262)),
        0.060,
        0.058,
        0.01,
        sq=(1, 0.86, 1),
        fr=None,
        tag="snout",
        sig=0.013,
    )
    A.nosep = np.array((0, -0.02, 0.26))
    B.nostril((0.0215, -0.018, 0.284), (0.0125, 0.0165, 0.022))
    B.jrc((0.045, -0.030, 0.02), (0.020, -0.030, 0.155), 0.045, 0.030)
    B.jel((0, -0.030, 0.175), (0.036, 0.026, 0.038))
    B.jel((0, -0.040, 0.08), (0.05, 0.03, 0.09), 0.03)
    B.cheek((0, -0.07, 0.06), (0.075, 0.05, 0.07))
    B.ear(
        (0.090, 0.095, -0.010),
        rz(-30) @ ry(10) @ rx(30),
        [("earL", (0.0, 0.045, 0), (0.058, 0.070, 0.016)), ("earTipL", (0.006, 0.100, 0.020), (0.040, 0.058, 0.014), rx(38))],
        tip=(0, 0.078, 0.008),
        inner=[((0, 0.05, 0.018), (0.042, 0.055, 0.014))],
    )
    B.eye((0.0835, 0.038, 0.098), (0.56, 0.05, 0.80), 0.0205)
    B.tongue((0, -0.006, 0.10), (0.028, 0.009, 0.075))
    B.mouth((0, -0.075, 0.20))
    A.build((-0.32, -0.012, -0.82), (0.32, 0.92, 0.92), 0.0066, 24000, zoom=[(0.44, 0.90, 1.5, 0.5)])
    headmasks(A)
    v = A.v
    h = A.h
    sn = A.grpin("disc")
    n1 = noise(v, 6, 3, 3) - 0.5
    A.base("#dfa091")
    A.paint(ss(0.0, 0.35, n1), "#e8b4a4", 0.6)
    A.paint(ss(0.60, 0.72, v[:, 1]) * (~A.hd), "#d69785", 0.6)
    A.paint(sn + A.hd * ss(0.21, 0.26, h[:, 2]), "#d98a80", 0.8)
    A.paint(A.inner, "#d5867c", 0.8)
    A.paint(ss(0.18, 0.04, v[:, 1]), "#c78c78", 0.6)
    A.paint(blob(v, (0.16, 0.55, -0.20), (0.12, 0.13, 0.12)) * 1.5 * (v[:, 0] > 0), "#4a3a36", 0.0)
    A.bump = np.full(A.N, 0.55)
    A.setfur(~sn, 0.35)
    A.fur[:] = 0.34
    A.setfur(sn, 0)
    A.setfur(A.hd, 0.3)
    A.info["fur"] = 0.010
    d = np.minimum(np.linalg.norm(A.Hl - [0.0215, -0.018, 0.27], axis=1), np.linalg.norm(A.Hl - [-0.0215, -0.018, 0.27], axis=1))
    A.paint(ss(0.024, 0.013, d), "#7a3a36", 0.95)
    A.paint(A.on("hoof") * ss(0.075, 0.055, v[:, 1]), "#6a5148")
    A.fur *= 1 - A.on("hoof")
    finish_face(A, mouth="#a34d52", rim="#a86a5e", rimw=1.25)
    A.gloss = np.maximum(A.gloss, sn * 0.55)
    A.topy = 0.66
    return A


MAKE = dict(horse=horse, zebra=zebra, okapi=okapi, giraffe=giraffe, sheep=sheep, pig=pig)


def finished(n):
    """adds what every one of these animals shares: touch zones and the way the hair lies"""
    A = MAKE[n]()
    quadzones(A, nose=0.075, head=0.12, leg=0.075)
    return A, flow(A, std_dirs(A, tail=(0, -1, -0.1), ear=(0.3, 0.9, -0.1), neck=(0, -0.7, -0.7)))


ANIMALS = {n: (lambda n=n: finished(n)) for n in MAKE}

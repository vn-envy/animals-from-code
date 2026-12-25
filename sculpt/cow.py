"""The cow, from bones to paint."""

from kit import *


def cow():
    A = Beast(
        "cow",
        grain=520,
        deep=0.80,
        edge=0.10,
        rough=0.75,
        lid="#40322b",
        lash=1,
        iris="#5b3218",
        iris2="#24130a",
        pupil="wide",
        tongue="#d5868a",
        second="#2c211c",
        spec=0.5,
    )
    # ---------- skeleton ----------
    A.bone("pelvis", "", (0, 0.74, -0.40))
    A.bone("spine", "pelvis", (0, 0.76, -0.15))
    A.bone("belly", "spine", (0, 0.62, -0.02))
    A.bone("chest", "spine", (0, 0.76, 0.16))
    A.bone("neck1", "chest", (0, 0.80, 0.42))
    A.bone("neck2", "neck1", (0, 0.90, 0.57))
    A.bone("head", "neck2", (0, 1.02, 0.71))
    H = Frame((0, 1.045, 0.755), rx(34))
    JP = H.p((0, -0.045, 0.0))
    JO = 17
    J = Frame(JP, H.R @ rx(JO))
    A.bone("jaw", "head", JP)
    A.bone("earL", "head", H.p((0.088, 0.035, -0.015)), True)
    A.bone("armL", "chest", (0.135, 0.68, 0.40), True)
    A.bone("foreL", "armL", (0.125, 0.50, 0.34), True)
    A.bone("cannL", "foreL", (0.115, 0.275, 0.385), True)
    A.bone("ffootL", "cannL", (0.115, 0.095, 0.385), True)
    A.bone("thighL", "pelvis", (0.115, 0.74, -0.42), True)
    A.bone("shinL", "thighL", (0.15, 0.50, -0.31), True)
    A.bone("hockL", "shinL", (0.12, 0.315, -0.545), True)
    A.bone("hfootL", "hockL", (0.12, 0.095, -0.51), True)
    T = [(0, 0.925, -0.59), (0, 0.86, -0.685), (0, 0.70, -0.715), (0, 0.53, -0.715), (0, 0.37, -0.715)]
    for i in range(4):
        A.bone(f"tail{i+1}", f"tail{i}" if i else "pelvis", T[i])
    # ---------- body ----------
    A.group("body", 0.05)
    b = lambda *a, **k: A.el("body", *a, **k)
    b("chest", (0, 0.70, 0.27), (0.185, 0.255, 0.24), 0.1)
    b("spine", (0, 0.70, 0.02), (0.225, 0.265, 0.30), 0.12)
    b("belly", (0, 0.60, -0.04), (0.215, 0.195, 0.30), 0.1)
    b("pelvis", (0, 0.75, -0.36), (0.195, 0.20, 0.27), 0.1)
    A.rc("body", "pelvis", (0, 0.925, -0.40), (0, 0.925, 0.30), 0.045, 0.05, 0.09, bone2="chest")  # topline
    b("chest", (0, 0.95, 0.30), (0.055, 0.05, 0.13), 0.07)  # withers
    b("pelvis", (0.13, 0.905, -0.34), (0.05, 0.035, 0.06), 0.07, mirror=True)  # hook bones
    b("pelvis", (0.075, 0.87, -0.60), (0.045, 0.045, 0.05), 0.06, mirror=True)  # pin bones
    b("pelvis", (0, 0.90, -0.54), (0.05, 0.05, 0.09), 0.06)
    b("chest", (0, 0.52, 0.40), (0.085, 0.11, 0.13), 0.08)  # brisket
    b("chest", (0.13, 0.66, 0.36), (0.075, 0.16, 0.10), 0.06, mirror=True)  # shoulder blade
    A.rc("body", "chest", (0, 0.79, 0.36), (0, 0.92, 0.60), 0.155, 0.115, 0.09, sq=(0.62, 1, 1), bone2="neck1")
    A.rc("body", "neck1", (0, 0.90, 0.55), (0, 1.02, 0.71), 0.118, 0.092, 0.08, sq=(0.72, 1, 1), bone2="neck2")
    A.rc("body", "neck1", (0, 0.60, 0.50), (0, 0.86, 0.72), 0.045, 0.03, 0.09, sq=(0.5, 1, 1), bone2="neck2")  # dewlap
    b("pelvis", (0, 0.45, -0.33), (0.10, 0.085, 0.125), 0.05, tag="udder")
    for z in (-0.27, -0.38):
        A.rc("body", "pelvis", (0.045, 0.385, z), (0.05, 0.355, z), 0.017, 0.013, 0.02, mirror=True, tag="udder")
    # ---------- legs ----------
    A.group("fL", 0.055, mirror=True)
    A.group("hL", 0.06, mirror=True)
    l = lambda *a, **k: A.rc(*a, mirror=True, **k)
    l("fL", "armL", (0.125, 0.68, 0.40), (0.125, 0.51, 0.345), 0.088, 0.068, 0.05)
    l("fL", "foreL", (0.125, 0.51, 0.345), (0.116, 0.29, 0.385), 0.066, 0.040, 0.05)
    A.el("fL", "cannL", (0.115, 0.275, 0.388), (0.042, 0.045, 0.045), 0.03, mirror=True)
    l("fL", "cannL", (0.115, 0.27, 0.385), (0.115, 0.11, 0.383), 0.032, 0.029, 0.03)
    A.el("fL", "ffootL", (0.115, 0.10, 0.387), (0.039, 0.036, 0.041), 0.02, mirror=True)
    for dx in (-0.021, 0.021):
        A.rc(
            "fL",
            "ffootL",
            (0.115 + dx * 0.5, 0.075, 0.40),
            (0.115 + dx * 1.15, 0.022, 0.425),
            0.029,
            0.027,
            0.012,
            mirror=True,
            tag="hoof",
        )
    A.el("hL", "thighL", (0.115, 0.70, -0.40), (0.095, 0.17, 0.16), 0.06, mirror=True)
    l("hL", "thighL", (0.13, 0.62, -0.37), (0.145, 0.50, -0.335), 0.115, 0.082, 0.05)
    l("hL", "shinL", (0.147, 0.50, -0.335), (0.122, 0.33, -0.53), 0.078, 0.036, 0.05)
    A.el("hL", "hockL", (0.12, 0.325, -0.553), (0.036, 0.048, 0.04), 0.03, mirror=True)
    l("hL", "hockL", (0.12, 0.31, -0.543), (0.12, 0.11, -0.512), 0.036, 0.030, 0.03)
    A.el("hL", "hfootL", (0.12, 0.10, -0.508), (0.039, 0.036, 0.041), 0.02, mirror=True)
    for dx in (-0.021, 0.021):
        A.rc(
            "hL",
            "hfootL",
            (0.12 + dx * 0.5, 0.075, -0.49),
            (0.12 + dx * 1.15, 0.022, -0.465),
            0.029,
            0.027,
            0.012,
            mirror=True,
            tag="hoof",
        )
    # ---------- tail ----------
    A.group("tail", 0.04)
    for i in range(4):
        A.rc("tail", f"tail{i+1}", T[i], T[i + 1], 0.032 - 0.005 * i, 0.027 - 0.004 * i, 0.02)
    A.el("tail", "tail4", (0, 0.36, -0.715), (0.034, 0.085, 0.034), 0.02, tag="tuft")
    # ---------- head ----------
    A.group("skull", 0.05)
    s = lambda *a, **k: A.el("skull", *a, fr=H, sig=0.012, **k)
    s("head", (0, 0, -0.01), (0.088, 0.082, 0.095), 0.05)
    s("head", (0, 0.032, 0.055), (0.086, 0.05, 0.105), 0.05)
    A.rc("skull", "head", (0, 0.005, 0.09), (0, -0.018, 0.27), 0.066, 0.054, 0.05, sq=(0.95, 0.95, 1), fr=H, sig=0.012)
    s("head", (0, -0.026, 0.305), (0.076, 0.054, 0.058), 0.035, tag="muzzle")
    s("head", (0.052, -0.045, 0.03), (0.042, 0.066, 0.085), 0.04, mirror=True)  # cheek
    s("head", (0.072, 0.036, 0.072), (0.026, 0.022, 0.042), 0.025, mirror=True)  # brow
    s("head", (0.045, -0.012, 0.335), (0.026, 0.024, 0.022), 0.018, mirror=True, tag="muzzle")  # nostril wing
    s("head", (0, 0.082, -0.03), (0.048, 0.03, 0.045), 0.04, tag="poll")
    A.group("jaw", 0.02)
    jw = lambda *a, **k: A.el("jaw", *a, fr=J, sig=0.012, **k)
    A.rc("jaw", "jaw", (0.034, -0.045, 0.02), (0.022, -0.043, 0.20), 0.042, 0.03, 0.03, fr=J, mirror=False, sig=0.012)
    A.rc("jaw", "jaw", (-0.034, -0.045, 0.02), (-0.022, -0.043, 0.20), 0.042, 0.03, 0.03, fr=J, sig=0.012)
    jw("jaw", (0, -0.044, 0.255), (0.056, 0.026, 0.058), 0.03, tag="chin")
    jw("jaw", (0, -0.05, 0.13), (0.045, 0.03, 0.13), 0.03)
    A.group("cheekfill", 0.03)
    A.el("cheekfill", "head", (0, -0.055, 0.075), (0.06, 0.045, 0.07), 0.02, fr=H, sig=0.03)
    # ears
    A.group("eL", 0.03, mirror=True)
    E = Frame(H.p((0.085, 0.036, -0.018)), H.R @ rz(-14) @ ry(14))
    A.rc("eL", "earL", (-0.01, 0, 0), (0.05, 0, 0), 0.024, 0.03, 0.02, fr=E, mirror=True, sq=(1, 1, 0.6))
    A.el("eL", "earL", (0.095, 0, 0), (0.088, 0.046, 0.017), 0.02, fr=E, mirror=True, tag="ear")
    A.group("eiL", 0.012, op=1, mirror=True)
    A.el("eiL", "earL", (0.10, 0.0, 0.019), (0.074, 0.032, 0.017), 0.01, fr=E, mirror=True)
    # carve eyes and nostrils
    EP = H.p((0.0725, 0.0135, 0.083))
    ED = H.d(np.array([0.80, 0.10, 0.58]))
    ED /= np.linalg.norm(ED)
    A.group("eyeL", 0.008, op=1, mirror=True)
    A.el("eyeL", "head", EP, (0.0315,) * 3, 0.01, mirror=True)
    A.group("nosL", 0.008, op=1, mirror=True)
    A.el("nosL", "head", (0.047, -0.006, 0.358), (0.017, 0.011, 0.024), 0.01, rot=ry(28) @ rz(35), fr=H, mirror=True)
    # ---------- mesh ----------
    A.build((-0.36, -0.012, -0.80), (0.36, 1.30, 1.12), 0.0068, 17500, zoom=[(0.66, 1.2, 1.9)])
    v = A.v
    Hl = (v - H.o) @ H.R
    Jl = (v - J.o) @ J.R
    nH = A.n @ H.R
    nJ = A.n @ J.R
    g = A.grp
    tg = A.tag
    isH = np.isin(g, ["skull", "cheekfill"])
    isJ = g == "jaw"
    mouth = (
        (isH & (nH[:, 1] < -0.45) & (Hl[:, 2] > 0.06) & (np.abs(Hl[:, 0]) < 0.045) & (Hl[:, 1] < -0.03) & (Hl[:, 2] < 0.30))
        | (isJ & (nJ[:, 1] > 0.45) & (Jl[:, 2] > 0.05) & (np.abs(Jl[:, 0]) < 0.036) & (Jl[:, 2] < 0.27))
    ).astype(float)
    mouth = A.smooth(mouth, 2)
    # paint: black patches on white
    n1 = noise(v + [0.31, 0.2, 0.1], 2.9, 7, 2)
    p = 0.5 + (n1 - 0.52) * 2.6
    p = p - 1.1 * blob(v, (0, 0.40, 0), (0.5, 0.22, 0.6)) * 0.6 - ss(0.42, 0.18, v[:, 1]) * 0.8  # white legs and belly
    side = np.sign(v[:, 0])
    p += (
        0.9 * blob(v, (0.2, 0.80, 0.05), (0.18, 0.17, 0.22))
        + 0.9 * blob(v, (-0.2, 0.74, -0.28), (0.2, 0.24, 0.2))
        + 0.8 * blob(v, (0.18, 0.78, -0.48), (0.2, 0.16, 0.12))
        + 0.75 * blob(v, (-0.18, 0.84, 0.34), (0.16, 0.18, 0.16))
    )
    hd = isH | isJ
    blaze = ss(0.034, 0.052, np.abs(Hl[:, 0]) + 0.02 * (noise(v, 14, 3, 2) - 0.5))  # white blaze between dark eye patches
    ph = 0.15 + 0.85 * blaze * ss(0.27, 0.20, Hl[:, 2])
    ph = np.where(isJ | ((nH[:, 1] < -0.2) & (Hl[:, 1] < -0.04)), 0.95 * ss(0.26, 0.19, Hl[:, 2]), ph)
    nk = ss(0.62, 0.72, v[:, 2])
    p = np.where(hd | np.char.startswith(g.astype(str), "e"), ph, p * (1 - nk) + nk * 0.8)
    p = np.where(np.isin(g, ["eL", "eR"]), 0.95, p)
    p = A.smooth(np.clip(p, 0, 1), 2)
    pink = (
        blob(Hl, (0, -0.025, 0.345), (0.10, 0.075, 0.062)) * 1.5 * hd
        + blob(Jl, (0, -0.04, 0.30), (0.09, 0.06, 0.045)) * 1.3 * isJ
    )
    pink = np.where(tg == "udder", 1, pink)
    inner = np.isin(g, ["eL", "eR"]) & (((v - H.o) @ H.R)[:, 2] * 0 + nH[:, 2] > 0.35)
    pink = np.where(inner, 0.85, pink)
    pink = A.smooth(np.clip(pink, 0, 1), 2)
    dark = np.where(tg == "hoof", ss(0.066, 0.05, v[:, 1]), 0.0)
    eyeD = np.minimum(np.linalg.norm(v - EP, axis=1), np.linalg.norm(v - EP * [-1, 1, 1], axis=1))
    dark = np.maximum(dark, ss(0.041, 0.033, eyeD))
    nos = np.minimum(np.linalg.norm(Hl - [0.047, -0.006, 0.356], axis=1), np.linalg.norm(Hl - [-0.047, -0.006, 0.356], axis=1))
    dark = np.maximum(dark, ss(0.02, 0.012, nos) * 0.9)
    fur = np.full(len(v), 0.42)
    fur = np.where(hd, 0.24, fur)
    fur *= 1 - ss(0.17, 0.30, Hl[:, 2]) * hd
    fur = np.where(tg == "udder", 0.0, fur)
    fur = np.where(tg == "hoof", 0, fur)
    fur = np.where(tg == "tuft", 1, fur)
    fur = np.maximum(fur, 0.95 * blob(Hl, (0, 0.10, -0.01), (0.05, 0.05, 0.05)))
    fur = np.where(inner, 0.15, fur)
    fur *= 1 - ss(0.048, 0.034, eyeD)
    fur *= 1 - mouth
    fur = A.smooth(fur, 3)
    hz = -H.R[:, 2]

    def dirs(n):
        if n.startswith("tail"):
            return (0, -1, -0.1)
        if n in ("head", "jaw"):
            return hz
        if n[:-1] in ("ear",):
            return (1 if n[-1] == "L" else -1, -0.3, -0.2)
        if n[:-1] in ("arm", "fore", "cann", "ffoot", "thigh", "shin", "hock", "hfoot"):
            return (0, -1, -0.25)
        return (0, -0.45, -1)

    A.info.update(kind="cow", fur=0.013, jawShut=23.5, headR=H.R.tolist(), headO=H.o.tolist(), jawOpen=JO, eye=dict(r=0.0305))
    A.extra(type="eye", bone="head", pos=EP, dir=ED, r=0.0305, side=1, mirror=True)
    A.extra(
        type="horn",
        bone="head",
        path=[
            H.p(q).tolist() for q in [(0.045, 0.07, -0.045), (0.085, 0.092, -0.05), (0.118, 0.125, -0.035), (0.128, 0.165, -0.01)]
        ],
        r0=0.021,
        r1=0.004,
        mirror=True,
    )
    A.extra(type="tongue", bone="jaw", pos=J.p((0, -0.024, 0.17)), R=J.R, s=(0.034, 0.011, 0.115))
    A.extra(type="mouth", bone="head", pos=H.p((0, -0.05, 0.30)))
    Z = A.zone
    Z("nose", "head", H.p((0, -0.02, 0.33)), 0.085)
    Z("head", "head", H.p((0, 0.05, 0.06)), 0.11)
    Z("head", "head", H.p((0, 0, 0.18)), 0.08)
    Z("ear", "earL", E.p((0.10, 0, 0)), 0.085, True)
    Z("neck", "neck1", (0, 0.88, 0.56), 0.13)
    Z("back", "spine", (0, 0.84, -0.05), 0.18)
    Z("back", "chest", (0, 0.84, 0.22), 0.17)
    Z("back", "pelvis", (0, 0.84, -0.38), 0.18)
    Z("belly", "belly", (0, 0.58, -0.02), 0.24)
    Z("chest", "chest", (0, 0.60, 0.34), 0.17)
    Z("leg", "foreL", (0.12, 0.40, 0.37), 0.09, True)
    Z("leg", "cannL", (0.115, 0.18, 0.385), 0.07, True)
    Z("leg", "ffootL", (0.115, 0.05, 0.40), 0.07, True)
    Z("leg", "shinL", (0.135, 0.42, -0.42), 0.11, True)
    Z("leg", "hockL", (0.12, 0.2, -0.53), 0.075, True)
    Z("leg", "hfootL", (0.12, 0.05, -0.49), 0.07, True)
    for i, q in enumerate(T[:4]):
        Z("tail", f"tail{i+1}", (np.array(q) + T[i + 1]) / 2, 0.075)
    look = dict(base="#f4ede2", second="#2c211c", pink="#e3a79c", dark="#2a211f", mouth="#a85055")
    A.base(look["base"])
    A.pat = p
    A.fur = np.zeros(len(v)) if "cow" == "elephant" else fur
    A.paint(ss(0.25, 0.75, pink), look["pink"])
    A.paint(ss(0.3, 0.7, dark), look["dark"])
    A.paint(ss(0.25, 0.7, mouth), look["mouth"])
    np_dark = np.clip(np.maximum(dark, np.maximum(mouth, 0)), 0, 1)
    A.pat = A.pat * (1 - ss(0.2, 0.6, np.maximum(np_dark, pink)))
    A.gloss = np.maximum(A.smooth(blob(Hl, (0, -0.02, 0.35), (0.085, 0.05, 0.045)) * hd, 1), mouth * 0.8)
    return A, flow(A, dirs)


ANIMALS = dict(cow=cow)

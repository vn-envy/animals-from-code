"""The dog, from bones to paint."""

from kit import *


def dog():
    A = Beast(
        "dog",
        grain=330,
        deep=0.42,
        edge=0.3,
        rough=0.8,
        lid="#2e211a",
        lash=0,
        iris="#5a3216",
        iris2="#24120a",
        pupil="round",
        tongue="#e07f89",
        second="#e6c795",
        spec=0.8,
    )
    A.bone("pelvis", "", (0, 0.80, -0.38))
    A.bone("spine", "pelvis", (0, 0.82, -0.14))
    A.bone("belly", "spine", (0, 0.68, -0.04))
    A.bone("chest", "spine", (0, 0.82, 0.12))
    A.bone("neck1", "chest", (0, 0.88, 0.36))
    A.bone("neck2", "neck1", (0, 1.02, 0.47))
    A.bone("head", "neck2", (0, 1.16, 0.56))
    H = Frame((0, 1.24, 0.62), rx(10))
    JP = H.p((0, -0.055, 0.015))
    JO = 18
    J = Frame(JP, H.R @ rx(JO))
    A.bone("jaw", "head", JP)
    A.bone("earL", "head", H.p((0.105, 0.055, -0.02)), True)
    A.bone("earTipL", "earL", H.p((0.150, -0.02, 0.0)), True)
    A.bone("armL", "chest", (0.115, 0.72, 0.36), True)
    A.bone("foreL", "armL", (0.115, 0.52, 0.24), True)
    A.bone("cannL", "foreL", (0.105, 0.17, 0.285), True)
    A.bone("ffootL", "cannL", (0.105, 0.065, 0.30), True)
    A.bone("thighL", "pelvis", (0.10, 0.78, -0.42), True)
    A.bone("shinL", "thighL", (0.13, 0.50, -0.28), True)
    A.bone("hockL", "shinL", (0.112, 0.265, -0.545), True)
    A.bone("hfootL", "hockL", (0.112, 0.065, -0.51), True)
    T = [(0, 0.88, -0.58), (0, 0.86, -0.72), (0, 0.80, -0.86), (0, 0.74, -1.0), (0, 0.70, -1.13), (0, 0.69, -1.24)]
    for i in range(5):
        A.bone(f"tail{i+1}", f"tail{i}" if i else "pelvis", T[i])
    A.group("body", 0.05)
    b = lambda *a, **k: A.el("body", *a, **k)
    b("chest", (0, 0.73, 0.20), (0.165, 0.225, 0.23), 0.09)
    b("spine", (0, 0.755, -0.04), (0.155, 0.175, 0.26), 0.11)
    b("belly", (0, 0.70, -0.12), (0.135, 0.15, 0.22), 0.09)
    b("pelvis", (0, 0.79, -0.38), (0.145, 0.145, 0.20), 0.09)
    A.rc("body", "pelvis", (0, 0.885, -0.42), (0, 0.905, 0.22), 0.05, 0.06, 0.08, bone2="chest")
    b("chest", (0, 0.68, 0.36), (0.12, 0.165, 0.12), 0.08)
    b("chest", (0.105, 0.74, 0.28), (0.06, 0.14, 0.10), 0.06, mirror=True)
    A.rc("body", "chest", (0, 0.84, 0.28), (0, 1.04, 0.48), 0.155, 0.118, 0.09, sq=(0.86, 1, 1), bone2="neck1")
    A.rc("body", "neck1", (0, 1.0, 0.46), (0, 1.17, 0.56), 0.118, 0.108, 0.08, sq=(0.9, 1, 1), bone2="neck2")
    A.rc("body", "chest", (0, 0.72, 0.41), (0, 0.93, 0.49), 0.075, 0.05, 0.08, bone2="neck1")
    A.group("fL", 0.045, mirror=True)
    A.group("hL", 0.055, mirror=True)
    l = lambda *a, **k: A.rc(*a, mirror=True, **k)
    l("fL", "armL", (0.112, 0.70, 0.33), (0.114, 0.52, 0.25), 0.082, 0.064, 0.04)
    l("fL", "foreL", (0.114, 0.52, 0.25), (0.105, 0.18, 0.285), 0.058, 0.040, 0.04)
    A.el("fL", "foreL", (0.112, 0.40, 0.215), (0.028, 0.15, 0.035), 0.04, mirror=True, tag="feather")
    A.el("fL", "cannL", (0.105, 0.17, 0.285), (0.042, 0.045, 0.042), 0.03, mirror=True)
    l("fL", "cannL", (0.105, 0.165, 0.285), (0.105, 0.075, 0.30), 0.039, 0.040, 0.03)

    def paw(gr, bone, x, z):
        A.el(gr, bone, (x, 0.042, z + 0.028), (0.056, 0.042, 0.07), 0.025, mirror=True, tag="paw")
        for i, (dx, dz) in enumerate([(-0.036, 0.058), (-0.013, 0.078), (0.013, 0.078), (0.036, 0.058)]):
            A.el(gr, bone, (x + dx, 0.032, z + 0.018 + dz), (0.0185, 0.029, 0.034), 0.010, mirror=True, tag="paw")

    paw("fL", "ffootL", 0.106, 0.30)
    A.el("hL", "thighL", (0.10, 0.70, -0.40), (0.085, 0.175, 0.155), 0.06, mirror=True)
    l("hL", "thighL", (0.115, 0.64, -0.36), (0.125, 0.51, -0.30), 0.105, 0.078, 0.05)
    l("hL", "shinL", (0.125, 0.51, -0.30), (0.112, 0.28, -0.53), 0.072, 0.036, 0.05)
    A.el("hL", "thighL", (0.10, 0.62, -0.52), (0.05, 0.15, 0.06), 0.06, mirror=True, tag="feather")
    A.el("hL", "hockL", (0.112, 0.275, -0.55), (0.034, 0.045, 0.038), 0.03, mirror=True)
    l("hL", "hockL", (0.112, 0.26, -0.54), (0.112, 0.075, -0.51), 0.036, 0.037, 0.03)
    paw("hL", "hfootL", 0.113, -0.51)
    A.group("tail", 0.05)
    R = [0.045, 0.05, 0.052, 0.048, 0.038, 0.016]
    for i in range(5):
        A.rc("tail", f"tail{i+1}", T[i], T[i + 1], R[i], R[i + 1], 0.02, tag="tail")
    # head
    A.group("skull", 0.06)
    s = lambda *a, **k: A.el("skull", *a, fr=H, sig=0.013, **k)
    s("head", (0, 0.025, 0.0), (0.125, 0.115, 0.13), 0.05)
    s("head", (0, 0.055, 0.055), (0.105, 0.075, 0.085), 0.05)
    A.rc("skull", "head", (0, -0.012, 0.10), (0, -0.025, 0.265), 0.072, 0.052, 0.045, sq=(1, 0.92, 1), fr=H, sig=0.013)
    s("head", (0, -0.026, 0.275), (0.052, 0.045, 0.038), 0.03)
    s("head", (0.032, -0.040, 0.235), (0.034, 0.032, 0.055), 0.025, mirror=True)  # flews
    s("head", (0.07, -0.035, 0.035), (0.052, 0.065, 0.075), 0.04, mirror=True)
    s("head", (0.052, 0.058, 0.095), (0.032, 0.022, 0.032), 0.025, mirror=True)
    A.group("nose", 0.012)
    A.el("nose", "head", (0, 0.004, 0.312), (0.034, 0.025, 0.022), 0.01, fr=H, tag="nose", sig=0.01)
    A.group("jaw", 0.02)
    for q in (1, -1):
        A.rc("jaw", "jaw", (q * 0.042, -0.032, 0.02), (q * 0.018, -0.030, 0.215), 0.036, 0.022, 0.03, fr=J, sig=0.012)
    A.el("jaw", "jaw", (0, -0.028, 0.225), (0.034, 0.021, 0.034), 0.025, fr=J, sig=0.012)
    A.el("jaw", "jaw", (0, -0.035, 0.11), (0.04, 0.024, 0.11), 0.03, fr=J, sig=0.012)
    A.group("cheekfill", 0.03)
    A.el("cheekfill", "head", (0, -0.05, 0.06), (0.068, 0.05, 0.06), 0.02, fr=H, sig=0.03)
    A.group("eL", 0.028, mirror=True)
    E = Frame(H.p((0.105, 0.062, -0.018)), H.R)
    A.rc(
        "eL", "earL", (-0.01, 0.01, 0), (0.044, -0.03, 0.004), 0.034, 0.036, 0.02, fr=E, mirror=True, sq=(0.62, 1, 1.3), tag="ear"
    )
    A.el("eL", "earTipL", (0.050, -0.105, 0.012), (0.022, 0.095, 0.062), 0.035, rot=rz(6), fr=E, mirror=True, tag="ear")
    EP = H.p((0.0575, 0.034, 0.108))
    ED = H.d(np.array([0.30, 0.05, 0.95]))
    ED /= np.linalg.norm(ED)
    A.group("eyeL", 0.008, op=1, mirror=True)
    A.el("eyeL", "head", EP, (0.0345,) * 3, 0.01, mirror=True)
    A.group("nosL", 0.005, op=1, mirror=True)
    A.el("nosL", "head", (0.0155, 0.0, 0.331), (0.0075, 0.0065, 0.012), 0.005, fr=H, mirror=True)
    A.build((-0.32, -0.012, -1.36), (0.32, 1.48, 1.08), 0.0068, 19000, zoom=[(0.52, 1.1, 1.8)])
    v = A.v
    Hl = (v - H.o) @ H.R
    Jl = (v - J.o) @ J.R
    nH = A.n @ H.R
    nJ = A.n @ J.R
    g = A.grp
    tg = A.tag
    isH = np.isin(g, ["skull", "cheekfill", "nose"])
    isJ = g == "jaw"
    isE = np.isin(g, ["eL", "eR"])
    hd = isH | isJ
    mouth = (
        (isH & (nH[:, 1] < -0.45) & (Hl[:, 2] > 0.045) & (np.abs(Hl[:, 0]) < 0.04) & (Hl[:, 1] < -0.03) & (Hl[:, 2] < 0.25))
        | (isJ & (nJ[:, 1] > 0.4) & (Jl[:, 2] > 0.04) & (np.abs(Jl[:, 0]) < 0.034) & (Jl[:, 2] < 0.215))
    ).astype(float)
    mouth = A.smooth(mouth, 2)
    # pale cream on chest, belly, muzzle, paws, feathers; deep gold on back and ears
    p = np.zeros(len(v)) + 0.12
    p += (
        0.55 * blob(v, (0, 0.62, 0.42), (0.16, 0.2, 0.16))
        + 0.26 * ss(0.62, 0.30, v[:, 1])
        + 0.5 * np.isin(tg, ["feather"])
        + 0.35 * blob(v, (0, 0.5, -0.05), (0.2, 0.12, 0.4))
    )
    p += np.where(
        hd,
        0.40 * blob(Hl, (0, -0.04, 0.24), (0.09, 0.07, 0.12))
        + 0.30 * blob(Hl, (0.055, 0.085, 0.10), (0.03, 0.02, 0.04))
        + 0.30 * blob(Hl, (-0.055, 0.085, 0.10), (0.03, 0.02, 0.04))
        + 0.3 * isJ,
        0,
    )
    p += np.where(np.isin(tg, ["tail"]) & (A.n[:, 1] < -0.1), 0.4, 0)
    p = np.where(isE, 0.0, p)
    p = A.smooth(np.clip(p, 0, 1), 4)
    pink = np.zeros(len(v))
    eyeD = np.minimum(np.linalg.norm(v - EP, axis=1), np.linalg.norm(v - EP * [-1, 1, 1], axis=1))
    dark = np.maximum(ss(0.0445, 0.0365, eyeD), np.where(tg == "nose", 1.0, 0))
    dark = A.smooth(dark, 1)
    lip = (
        isH & (nH[:, 1] < -0.5) & (Hl[:, 2] > 0.07) & (np.abs(Hl[:, 0]) >= 0.03) & (np.abs(Hl[:, 0]) < 0.052) & (Hl[:, 1] < -0.05)
    ) | (isJ & (nJ[:, 1] > 0.35) & (Jl[:, 2] > 0.07) & (np.abs(Jl[:, 0]) >= 0.028))
    dark = np.maximum(dark, A.smooth(lip.astype(float), 1) * 0.75)
    fur = np.full(len(v), 0.62)
    fur = np.where(hd, 0.27, fur)
    fur *= 1 - 0.55 * np.where(hd, ss(0.06, 0.26, Hl[:, 2]), 0)
    fur = np.where(tg == "feather", 1.0, fur)
    fur = np.where(tg == "tail", 1.0, fur)
    fur = np.maximum(fur, 0.95 * blob(v, (0, 0.74, 0.44), (0.2, 0.26, 0.2)))
    fur = np.where(tg == "paw", 0.22, fur)
    low = ss(0.42, 0.22, v[:, 1])
    fur = fur * (1 - low) + np.minimum(fur, 0.20) * low
    fur = np.where(isE, 0.55, fur)
    fur *= 1 - ss(0.054, 0.038, eyeD)
    fur = A.smooth(fur, 4)
    fur *= 1 - np.clip(dark * 1.5 * (tg == "nose"), 0, 1)
    fur *= 1 - mouth
    fur = np.where(tg == "nose", 0, fur)
    cn = rx(52) @ np.array([0, 1, 0])
    cd = np.abs((v - np.array([0, 0.985, 0.435])) @ cn)
    fur *= 1 - 0.75 * np.exp(-((cd / 0.034) ** 2)) * np.isin(g, ["body"])
    hz = -H.R[:, 2]

    def dirs(n):
        if n.startswith("tail"):
            return (0, -0.75, -0.6)
        if n in ("head", "jaw"):
            return hz
        if n.startswith("ear"):
            return (0.1 if n[-1] == "L" else -0.1, -1, -0.1)
        if n[:-1] in ("arm", "fore", "cann", "thigh", "shin", "hock"):
            return (0, -1, -0.55)
        if n[:-1] in ("ffoot", "hfoot"):
            return (0, -0.5, 0.8)
        if n == "belly":
            return (0, -0.8, -1)
        if n.startswith("neck") or n == "chest":
            return (0, -0.9, -0.5)
        return (0, -0.35, -1)

    A.info.update(kind="dog", fur=0.062, headR=H.R.tolist(), headO=H.o.tolist(), jawOpen=JO, jawShut=22, eye=dict(r=0.0335))
    X = A.extra
    X(type="eye", bone="head", pos=EP, dir=ED, r=0.0335, side=1, mirror=True)
    X(type="tongue", bone="jaw", pos=J.p((0, -0.012, 0.135)), R=J.R, s=(0.026, 0.008, 0.10))
    X(type="mouth", bone="head", pos=H.p((0, -0.06, 0.24)))
    for q in (1, -1):
        X(
            type="tooth",
            bone="head",
            path=[
                H.p(p_).tolist() for p_ in [(q * 0.027, -0.055, 0.262), (q * 0.028, -0.068, 0.264), (q * 0.027, -0.079, 0.261)]
            ],
            r0=0.0065,
            r1=0.001,
        )
        X(
            type="tooth",
            bone="jaw",
            path=[J.p(p_).tolist() for p_ in [(q * 0.020, -0.014, 0.228), (q * 0.0215, 0.0, 0.230), (q * 0.021, 0.010, 0.229)]],
            r0=0.0055,
            r1=0.001,
        )
    CF = rx(52)
    X(
        type="collar",
        bone="neck1",
        pos=np.array((0, 0.985, 0.447)),
        R=CF @ rx(90),
        r=0.166,
        w=0.015,
        sx=0.95,
        color="#c8322b",
        bell=0.026,
        bellAt=(0, 0.190, 0.014),
    )
    Z = A.zone
    Z("nose", "head", H.p((0, -0.01, 0.30)), 0.06)
    Z("head", "head", H.p((0, 0.05, 0.0)), 0.15)
    Z("head", "head", H.p((0, -0.02, 0.18)), 0.075)
    Z("ear", "earTipL", E.p((0.05, -0.08, 0.0)), 0.085, True)
    Z("neck", "neck1", (0, 0.98, 0.44), 0.14)
    Z("chest", "chest", (0, 0.68, 0.36), 0.17)
    Z("back", "chest", (0, 0.86, 0.12), 0.15)
    Z("back", "spine", (0, 0.86, -0.12), 0.15)
    Z("back", "pelvis", (0, 0.86, -0.36), 0.16)
    Z("belly", "belly", (0, 0.64, -0.08), 0.17)
    Z("leg", "foreL", (0.11, 0.38, 0.26), 0.08, True)
    Z("leg", "cannL", (0.105, 0.18, 0.285), 0.07, True)
    Z("leg", "ffootL", (0.106, 0.05, 0.34), 0.085, True)
    Z("leg", "shinL", (0.12, 0.42, -0.40), 0.10, True)
    Z("leg", "hockL", (0.112, 0.2, -0.53), 0.07, True)
    Z("leg", "hfootL", (0.113, 0.05, -0.47), 0.085, True)
    for i in range(5):
        Z("tail", f"tail{i+1}", (np.array(T[i]) + T[i + 1]) / 2, 0.085)
    look = dict(base="#b9772f", second="#e6c795", pink="#e7b7a6", dark="#1c1513", mouth="#96434a")
    A.base(look["base"])
    A.pat = p
    A.fur = np.zeros(len(v)) if "dog" == "elephant" else fur
    A.paint(ss(0.25, 0.75, pink), look["pink"])
    A.paint(ss(0.3, 0.7, dark), look["dark"])
    A.paint(ss(0.25, 0.7, mouth), look["mouth"])
    np_dark = np.clip(np.maximum(dark, np.maximum(mouth, 0)), 0, 1)
    A.pat = A.pat * (1 - ss(0.2, 0.6, np.maximum(np_dark, pink)))
    A.gloss = np.maximum(np.where(tg == "nose", 1.0, 0), mouth * 0.8)
    return A, flow(A, dirs)


ANIMALS = dict(dog=dog)

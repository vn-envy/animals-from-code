"""The cat, from bones to paint."""

from kit import *


def cat():
    A = Beast(
        "cat",
        grain=390,
        deep=0.45,
        edge=0.2,
        rough=0.8,
        lid="#b9773a",
        lash=0,
        iris="#a9b045",
        iris2="#5b7a30",
        pupil="slit",
        tongue="#e88f95",
        second="#a04c18",
        spec=0.7,
    )
    A.bone("pelvis", "", (0, 0.76, -0.42))
    A.bone("spine", "pelvis", (0, 0.78, -0.16))
    A.bone("belly", "spine", (0, 0.64, -0.06))
    A.bone("chest", "spine", (0, 0.78, 0.12))
    A.bone("neck1", "chest", (0, 0.83, 0.36))
    A.bone("neck2", "neck1", (0, 0.94, 0.46))
    A.bone("head", "neck2", (0, 1.04, 0.54))
    H = Frame((0, 1.12, 0.62), rx(4))
    JP = H.p((0, -0.062, 0.02))
    JO = 20
    J = Frame(JP, H.R @ rx(JO))
    A.bone("jaw", "head", JP)
    A.bone("earL", "head", H.p((0.105, 0.125, -0.02)), True)
    A.bone("armL", "chest", (0.095, 0.68, 0.34), True)
    A.bone("foreL", "armL", (0.10, 0.47, 0.23), True)
    A.bone("cannL", "foreL", (0.09, 0.14, 0.28), True)
    A.bone("ffootL", "cannL", (0.09, 0.05, 0.295), True)
    A.bone("thighL", "pelvis", (0.09, 0.73, -0.46), True)
    A.bone("shinL", "thighL", (0.12, 0.48, -0.30), True)
    A.bone("hockL", "shinL", (0.10, 0.235, -0.565), True)
    A.bone("hfootL", "hockL", (0.10, 0.05, -0.525), True)
    T = [
        (0, 0.80, -0.62),
        (0, 0.78, -0.76),
        (0, 0.72, -0.90),
        (0, 0.66, -1.03),
        (0, 0.61, -1.16),
        (0, 0.58, -1.29),
        (0, 0.565, -1.41),
    ]
    for i in range(6):
        A.bone(f"tail{i+1}", f"tail{i}" if i else "pelvis", T[i])
    A.group("body", 0.05)
    b = lambda *a, **k: A.el("body", *a, **k)
    b("chest", (0, 0.70, 0.20), (0.135, 0.175, 0.21), 0.09)
    b("spine", (0, 0.705, -0.06), (0.14, 0.165, 0.28), 0.11)
    b("belly", (0, 0.655, -0.14), (0.125, 0.145, 0.23), 0.09)
    b("pelvis", (0, 0.725, -0.42), (0.128, 0.135, 0.20), 0.09)
    A.rc("body", "pelvis", (0, 0.80, -0.46), (0, 0.825, 0.24), 0.045, 0.05, 0.08, bone2="chest")
    b("chest", (0, 0.66, 0.34), (0.10, 0.13, 0.10), 0.08)
    b("chest", (0.085, 0.73, 0.27), (0.05, 0.12, 0.09), 0.06, mirror=True)
    A.rc("body", "chest", (0, 0.79, 0.28), (0, 0.95, 0.45), 0.13, 0.105, 0.09, bone2="neck1")
    A.rc("body", "neck1", (0, 0.92, 0.43), (0, 1.06, 0.54), 0.105, 0.105, 0.08, bone2="neck2")
    A.group("fL", 0.045, mirror=True)
    A.group("hL", 0.055, mirror=True)
    l = lambda *a, **k: A.rc(*a, mirror=True, **k)
    l("fL", "armL", (0.095, 0.67, 0.32), (0.10, 0.47, 0.24), 0.068, 0.052, 0.04)
    l("fL", "foreL", (0.10, 0.47, 0.24), (0.09, 0.14, 0.28), 0.047, 0.034, 0.04)
    l("fL", "cannL", (0.09, 0.135, 0.28), (0.09, 0.06, 0.295), 0.034, 0.036, 0.03)

    def paw(gr, bone, x, z):
        A.el(gr, bone, (x, 0.036, z + 0.022), (0.047, 0.036, 0.058), 0.025, mirror=True, tag="paw")
        for i, (dx, dz) in enumerate([(-0.030, 0.046), (-0.011, 0.062), (0.011, 0.062), (0.030, 0.046)]):
            A.el(gr, bone, (x + dx, 0.028, z + 0.014 + dz), (0.016, 0.025, 0.028), 0.009, mirror=True, tag="paw")

    paw("fL", "ffootL", 0.09, 0.295)
    A.el("hL", "thighL", (0.088, 0.64, -0.42), (0.078, 0.165, 0.155), 0.06, mirror=True)
    l("hL", "thighL", (0.10, 0.60, -0.38), (0.115, 0.49, -0.32), 0.10, 0.072, 0.05)
    l("hL", "shinL", (0.115, 0.49, -0.32), (0.10, 0.25, -0.55), 0.064, 0.032, 0.05)
    A.el("hL", "hockL", (0.10, 0.24, -0.568), (0.030, 0.038, 0.032), 0.03, mirror=True)
    l("hL", "hockL", (0.10, 0.225, -0.56), (0.10, 0.06, -0.525), 0.031, 0.033, 0.03)
    paw("hL", "hfootL", 0.10, -0.525)
    A.group("tail", 0.045)
    R = [0.040, 0.038, 0.037, 0.036, 0.036, 0.035, 0.028]
    for i in range(6):
        A.rc("tail", f"tail{i+1}", T[i], T[i + 1], R[i], R[i + 1], 0.02, tag="tail")
    A.group("skull", 0.05)
    s = lambda *a, **k: A.el("skull", *a, fr=H, sig=0.013, **k)
    s("head", (0, 0.02, 0.0), (0.165, 0.145, 0.145), 0.05)
    s("head", (0, 0.065, 0.05), (0.12, 0.075, 0.085), 0.05)
    s("head", (0.085, -0.045, 0.045), (0.075, 0.065, 0.085), 0.05, mirror=True)  # cheeks
    s("head", (0, -0.012, 0.13), (0.040, 0.042, 0.055), 0.04)  # nose bridge
    s("head", (0.030, -0.052, 0.148), (0.040, 0.032, 0.040), 0.022, mirror=True, tag="pad")  # whisker pads
    A.group("nose", 0.008)
    A.el("nose", "head", (0, -0.018, 0.183), (0.018, 0.012, 0.012), 0.01, fr=H, tag="nose", sig=0.01)
    A.el("nose", "head", (0, -0.030, 0.180), (0.007, 0.012, 0.010), 0.012, fr=H, tag="nose", sig=0.01)
    A.group("jaw", 0.018)
    for q in (1, -1):
        A.rc("jaw", "jaw", (q * 0.050, -0.020, 0.015), (q * 0.016, -0.024, 0.105), 0.034, 0.022, 0.03, fr=J, sig=0.012)
    A.el("jaw", "jaw", (0, -0.022, 0.112), (0.034, 0.021, 0.026), 0.025, fr=J, sig=0.012, tag="chin")
    A.el("jaw", "jaw", (0, -0.028, 0.05), (0.045, 0.022, 0.06), 0.03, fr=J, sig=0.012)
    A.group("cheekfill", 0.03)
    A.el("cheekfill", "head", (0, -0.05, 0.03), (0.075, 0.05, 0.05), 0.02, fr=H, sig=0.03)
    A.group("eL", 0.03, mirror=True)
    E = Frame(H.p((0.100, 0.110, -0.025)), H.R @ rz(-20) @ ry(16))
    A.el("eL", "earL", (0, 0.045, 0), (0.070, 0.105, 0.030), 0.02, fr=E, mirror=True, tag="ear")
    A.rc(
        "eL",
        "earL",
        (0.0, 0.08, -0.004),
        (0.004, 0.165, -0.004),
        0.032,
        0.012,
        0.03,
        fr=E,
        mirror=True,
        sq=(1, 1, 0.7),
        tag="ear",
    )
    A.group("eiL", 0.012, op=1, mirror=True)
    A.el("eiL", "earL", (0, 0.056, 0.030), (0.045, 0.080, 0.027), 0.01, rot=rx(4), fr=E, mirror=True)
    EP = H.p((0.0660, 0.022, 0.104))
    ED = H.d(np.array([0.30, 0.03, 0.95]))
    ED /= np.linalg.norm(ED)
    A.group("eyeL", 0.010, op=1, mirror=True)
    A.el("eyeL", "head", EP, (0.0395, 0.0385, 0.0395), 0.01, mirror=True)
    A.build((-0.32, -0.012, -1.52), (0.32, 1.46, 0.92), 0.0068, 19000, zoom=[(0.46, 0.95, 1.9)])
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
        (
            isH
            & (nH[:, 1] < -0.35)
            & (Hl[:, 2] > 0.01)
            & (Hl[:, 2] < 0.160)
            & (np.abs(Hl[:, 0]) < 0.052)
            & (Hl[:, 1] < -0.05)
            & (Hl[:, 1] > -0.11)
        )
        | (isJ & (nJ[:, 1] > 0.22) & (Jl[:, 2] > 0.0) & (Jl[:, 2] < 0.122) & (np.abs(Jl[:, 0]) < 0.05))
    ).astype(float)
    mouth = A.smooth(mouth, 2)
    # mackerel tabby: phase runs along the spine, rings round legs and tail
    wob = noise(v, 4, 5, 2) - 0.5
    st = 0.5 + 0.5 * np.sin((v[:, 2] * 1.0 + 0.16 * np.abs(v[:, 0]) + 0.10 * (v[:, 1] - 0.7) + wob * 0.085) * 2 * np.pi / 0.092)
    st = (
        st * ss(0.50, 0.66, v[:, 1])
        + (1 - ss(0.50, 0.66, v[:, 1])) * (0.5 + 0.5 * np.sin((v[:, 1] + wob * 0.03) * 2 * np.pi / 0.095)) * 0.86
    )
    tl = tg == "tail"
    s_t = v @ np.array([0, -0.30, -0.95])
    st = np.where(tl, 0.5 + 0.5 * np.sin(s_t * 2 * np.pi / 0.115) + 0.1, st)
    sp = (
        blob(np.stack([v[:, 0], v[:, 1] * 0, v[:, 2] * 0], 1), (0, 0, 0), (0.028, 1, 1))
        * ss(0.76, 0.84, v[:, 1])
        * ss(0.42, 0.30, v[:, 2])
    )
    st = np.maximum(st, sp * (~tl) * 1.0)
    # face: M on the forehead, cheek lines
    ang = np.degrees(np.arctan2(Hl[:, 0], np.maximum(Hl[:, 1] + 0.02, 1e-3)))
    fm = (0.5 + 0.5 * np.cos(ang * 2 * np.pi / 22)) * ss(0.055, 0.085, Hl[:, 1]) * ss(-0.10, -0.02, Hl[:, 2])
    ck = (
        (0.5 + 0.5 * np.sin((Hl[:, 1] + 0.35 * np.abs(Hl[:, 0]) + wob * 0.02) * 2 * np.pi / 0.052))
        * ss(0.115, 0.135, np.abs(Hl[:, 0]))
        * ss(0.10, 0.04, Hl[:, 2])
        * ss(0.07, 0.02, Hl[:, 1])
    )
    st = np.where(hd, np.maximum(fm, ck) * 0.95, st)
    st = np.where(isE, 0.15, st)
    white = (
        1.3 * blob(Hl, (0, -0.075, 0.15), (0.075, 0.055, 0.09)) * hd
        + 1.0 * isJ
        + 0.9 * blob(Hl, (0, 0.0, 0.17), (0.018, 0.05, 0.05)) * isH
    )
    white = np.maximum(white, 1.25 * blob(v, (0, 0.68, 0.42), (0.095, 0.24, 0.12)))
    white = np.maximum(white, 1.1 * blob(v, (0, 0.50, -0.05), (0.10, 0.07, 0.45)))
    white = np.maximum(white, ss(0.12, 0.085, v[:, 1]))
    white = np.maximum(white, 1.2 * blob(v, (0, 0.92, 0.55), (0.10, 0.12, 0.12)))
    white = np.where(tl & (s_t > 1.135), 1, white) * (~isE)
    p = np.clip(st * (1 - np.clip(white * 1.2, 0, 1)), 0, 1)
    p = A.smooth(p, 1, 0.4)
    inner = isE & ((A.n @ (E.R))[:, 2] * 0 + nH[:, 2] > 0.30)
    pink = np.where(inner, 0.95, 0) + np.where(tg == "nose", 1.0, 0)
    pink = A.smooth(pink, 1)
    white = A.smooth(np.clip(white, 0, 1), 3)
    eyeD = np.minimum(np.linalg.norm(v - EP, axis=1), np.linalg.norm(v - EP * [-1, 1, 1], axis=1))
    dark = ss(0.0475, 0.041, eyeD)
    fur = np.full(len(v), 0.70)
    fur = np.where(hd, 0.52, fur)
    fur *= 1 - 0.72 * np.where(hd, ss(0.06, 0.15, Hl[:, 2]), 0)
    fur = np.where(tl, 0.95, fur)
    fur = np.maximum(fur, 1.0 * blob(v, (0, 0.74, 0.42), (0.16, 0.22, 0.16)))
    fur = np.maximum(fur, 0.95 * blob(np.abs(Hl) * [1, 0, 1] + [0, 1, 0] * Hl, (0.145, -0.05, 0.0), (0.05, 0.07, 0.07)))
    low = ss(0.42, 0.20, v[:, 1])
    fur = fur * (1 - low) + 0.24 * low
    fur = np.where(isE, 0.30, fur)
    fur = np.where(inner, 0.35, fur)
    fur *= 1 - ss(0.056, 0.044, eyeD)
    fur = A.smooth(fur, 4)
    fur *= 1 - mouth
    fur = np.where(tg == "nose", 0, fur)
    cn = rx(48) @ np.array([0, 1, 0])
    cd = np.abs((v - np.array([0, 0.905, 0.405])) @ cn)
    fur *= 1 - 0.75 * np.exp(-((cd / 0.034) ** 2)) * np.isin(g, ["body"])
    hz = -H.R[:, 2]

    def dirs(n):
        if n.startswith("tail"):
            return (0, -0.30, -0.95)
        if n in ("head", "jaw"):
            return hz * 1.0 + np.array([0, -0.12, 0])
        if n.startswith("ear"):
            return (0.15 if n[-1] == "L" else -0.15, 1, -0.1)
        if n[:-1] in ("arm", "fore", "cann", "thigh", "shin", "hock"):
            return (0, -1, -0.4)
        if n[:-1] in ("ffoot", "hfoot"):
            return (0, -0.5, 0.8)
        if n.startswith("neck") or n == "chest":
            return (0, -0.8, -0.55)
        return (0, -0.35, -1)

    A.info.update(
        kind="cat", fur=0.050, headR=H.R.tolist(), headO=H.o.tolist(), jawOpen=JO, jawShut=24, white=1, eye=dict(r=0.0385)
    )
    X = A.extra
    X(type="eye", bone="head", pos=EP, dir=ED, r=0.0385, side=1, mirror=True)
    X(type="tongue", bone="jaw", pos=J.p((0, -0.008, 0.062)), R=J.R, s=(0.022, 0.007, 0.048))
    X(type="mouth", bone="head", pos=H.p((0, -0.07, 0.14)))
    for q in (1, -1):
        X(
            type="tooth",
            bone="head",
            path=[
                H.p(p_).tolist() for p_ in [(q * 0.020, -0.072, 0.150), (q * 0.020, -0.084, 0.151), (q * 0.019, -0.093, 0.148)]
            ],
            r0=0.0045,
            r1=0.0008,
        )
        for i, (a, y, ln) in enumerate([(12, 0.006, 0.20), (2, -0.004, 0.22), (-9, -0.014, 0.21), (-20, -0.024, 0.17)]):
            a = np.radians(a)
            o = np.array([q * 0.052, -0.050 + y, 0.158])
            d = np.array([q * np.cos(a), np.sin(a), -0.12])
            X(
                type="whisker",
                bone="head",
                path=[H.p(o + d * ln * t + np.array([0, -0.030 * t * t, -0.02 * t * t])).tolist() for t in (0, 0.35, 0.7, 1)],
                r0=0.0016,
                r1=0.0004,
            )
    X(
        type="collar",
        bone="neck1",
        pos=np.array((0, 0.905, 0.405)),
        R=rx(48) @ rx(90),
        r=0.133,
        w=0.0125,
        sx=0.98,
        color="#2f6f8f",
        bell=0.026,
        bellAt=(0, 0.153, 0.012),
    )
    Z = A.zone
    Z("nose", "head", H.p((0, -0.03, 0.165)), 0.05)
    Z("head", "head", H.p((0, 0.03, 0.0)), 0.19)
    Z("ear", "earL", E.p((0, 0.09, 0)), 0.085, True)
    Z("neck", "neck1", (0, 0.92, 0.42), 0.13)
    Z("chest", "chest", (0, 0.64, 0.34), 0.15)
    Z("back", "chest", (0, 0.78, 0.12), 0.14)
    Z("back", "spine", (0, 0.78, -0.14), 0.14)
    Z("back", "pelvis", (0, 0.78, -0.40), 0.15)
    Z("belly", "belly", (0, 0.60, -0.10), 0.16)
    Z("leg", "foreL", (0.095, 0.33, 0.25), 0.075, True)
    Z("leg", "cannL", (0.09, 0.14, 0.28), 0.065, True)
    Z("leg", "ffootL", (0.09, 0.04, 0.33), 0.08, True)
    Z("leg", "shinL", (0.11, 0.38, -0.42), 0.10, True)
    Z("leg", "hockL", (0.10, 0.16, -0.545), 0.07, True)
    Z("leg", "hfootL", (0.10, 0.04, -0.49), 0.08, True)
    for i in range(6):
        Z("tail", f"tail{i+1}", (np.array(T[i]) + T[i + 1]) / 2, 0.085)
    look = dict(base="#dc9247", second="#a04c18", pink="#e3a094", dark="#3a2620", mouth="#a94c55")
    A.base(look["base"])
    A.pat = p
    A.fur = np.zeros(len(v)) if "cat" == "elephant" else fur
    A.paint(ss(0.3, 0.7, white), "#efe2cd")
    A.paint(ss(0.25, 0.75, pink), look["pink"])
    A.paint(ss(0.3, 0.7, dark), look["dark"])
    A.paint(ss(0.25, 0.7, mouth), look["mouth"])
    np_dark = np.clip(np.maximum(dark, np.maximum(mouth, 0)), 0, 1)
    A.pat = A.pat * (1 - ss(0.2, 0.6, np.maximum(np_dark, pink)))
    A.gloss = np.maximum(np.where(tg == "nose", 0.6, 0), mouth * 0.8)
    return A, flow(A, dirs)


ANIMALS = dict(cat=cat)

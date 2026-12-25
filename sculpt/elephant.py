"""The elephant, from bones to paint."""

from kit import *


def elephant():
    A = Beast(
        "elephant",
        grain=60,
        edge=0.4,
        rough=0.88,
        lid="#7d726b",
        lash=1,
        iris="#8a5a26",
        iris2="#4b2c12",
        pupil="round",
        tongue="#d98a8a",
        second="#6d6a6c",
    )
    A.bone("pelvis", "", (0, 0.70, -0.40))
    A.bone("spine", "pelvis", (0, 0.72, -0.15))
    A.bone("belly", "spine", (0, 0.58, -0.02))
    A.bone("chest", "spine", (0, 0.72, 0.14))
    A.bone("neck1", "chest", (0, 0.76, 0.34))
    A.bone("head", "neck1", (0, 0.82, 0.50))
    H = Frame((0, 0.90, 0.64), rx(0))
    JP = H.p((0, -0.135, 0.02))
    JO = 16
    J = Frame(JP, H.R @ rx(JO + 18))
    A.bone("jaw", "head", JP)
    A.bone("earL", "head", H.p((0.150, 0.03, -0.06)), True)
    A.bone("earTipL", "earL", H.p((0.255, -0.02, -0.10)), True)
    A.bone("armL", "chest", (0.145, 0.62, 0.33), True)
    A.bone("foreL", "armL", (0.150, 0.42, 0.28), True)
    A.bone("cannL", "foreL", (0.145, 0.20, 0.315), True)
    A.bone("ffootL", "cannL", (0.145, 0.06, 0.32), True)
    A.bone("thighL", "pelvis", (0.135, 0.66, -0.42), True)
    A.bone("shinL", "thighL", (0.150, 0.40, -0.36), True)
    A.bone("hockL", "shinL", (0.145, 0.18, -0.445), True)
    A.bone("hfootL", "hockL", (0.145, 0.06, -0.44), True)
    T = [(0, 0.80, -0.655), (0, 0.70, -0.715), (0, 0.57, -0.73), (0, 0.44, -0.73), (0, 0.31, -0.73)]
    for i in range(4):
        A.bone(f"tail{i+1}", f"tail{i}" if i else "pelvis", T[i])
    # trunk path: down from the face, tip curling forward
    K = [
        (0, 0.835, 0.765),
        (0, 0.760, 0.825),
        (0, 0.670, 0.860),
        (0, 0.575, 0.875),
        (0, 0.480, 0.880),
        (0, 0.390, 0.885),
        (0, 0.305, 0.895),
        (0, 0.230, 0.915),
        (0, 0.170, 0.950),
        (0, 0.140, 1.000),
    ]
    KR = [0.098, 0.088, 0.077, 0.068, 0.061, 0.055, 0.049, 0.044, 0.040, 0.035]
    for i in range(9):
        A.bone(f"trunk{i+1}", f"trunk{i}" if i else "head", K[i])
    A.group("body", 0.06)
    b = lambda *a, **k: A.el("body", *a, **k)
    b("chest", (0, 0.68, 0.22), (0.215, 0.265, 0.25), 0.10)
    b("spine", (0, 0.70, -0.05), (0.255, 0.285, 0.30), 0.12)
    b("belly", (0, 0.58, -0.06), (0.235, 0.205, 0.32), 0.10)
    b("pelvis", (0, 0.70, -0.36), (0.215, 0.235, 0.27), 0.10)
    A.rc("body", "pelvis", (0, 0.86, -0.38), (0, 0.90, 0.12), 0.07, 0.085, 0.10, bone2="chest")
    b("chest", (0, 0.52, 0.34), (0.13, 0.13, 0.13), 0.08)
    A.rc("body", "chest", (0, 0.76, 0.26), (0, 0.85, 0.55), 0.185, 0.165, 0.10, bone2="neck1")
    A.group("fL", 0.07, mirror=True)
    A.group("hL", 0.075, mirror=True)
    l = lambda *a, **k: A.rc(*a, mirror=True, **k)
    l("fL", "armL", (0.135, 0.62, 0.30), (0.148, 0.42, 0.285), 0.125, 0.100, 0.05)
    l("fL", "foreL", (0.148, 0.42, 0.285), (0.145, 0.20, 0.315), 0.098, 0.080, 0.05)
    l("fL", "cannL", (0.145, 0.20, 0.315), (0.145, 0.075, 0.32), 0.079, 0.083, 0.04)
    A.rc(
        "fL",
        "ffootL",
        (0.145, 0.060, 0.325),
        (0.145, 0.045, 0.328),
        0.088,
        0.088,
        0.02,
        mirror=True,
        sq=(1, 0.55, 1.06),
        tag="foot",
    )
    l("hL", "thighL", (0.120, 0.62, -0.40), (0.148, 0.40, -0.365), 0.150, 0.108, 0.06)
    l("hL", "shinL", (0.148, 0.40, -0.365), (0.145, 0.18, -0.435), 0.100, 0.076, 0.05)
    l("hL", "hockL", (0.145, 0.18, -0.435), (0.145, 0.075, -0.44), 0.075, 0.080, 0.04)
    A.rc(
        "hL",
        "hfootL",
        (0.145, 0.060, -0.432),
        (0.145, 0.045, -0.428),
        0.084,
        0.084,
        0.02,
        mirror=True,
        sq=(1, 0.55, 1.08),
        tag="foot",
    )
    for nm, z0, bn in (("f", 0.328, "ffootL"), ("h", -0.428, "hfootL")):
        A.group(nm + "nL", 0.004, mirror=True)
        for a in (-62, -31, 0, 31, 62) if nm == "f" else (-48, -16, 16, 48):
            r = np.radians(a)
            A.el(
                nm + "nL",
                bn,
                (0.145 + np.sin(r) * 0.080, 0.024, z0 + np.cos(r) * 0.085),
                (0.0185, 0.019, 0.0095),
                0.004,
                rot=ry(a),
                mirror=True,
                tag="nail",
                sig=0.02,
            )
    A.group("tail", 0.05)
    for i in range(4):
        A.rc("tail", f"tail{i+1}", T[i], T[i + 1], 0.030 - 0.005 * i, 0.025 - 0.005 * i, 0.02)
    A.el("tail", "tail4", (0, 0.31, -0.73), (0.018, 0.055, 0.022), 0.02, tag="tuft")
    A.group("skull", 0.07)
    s = lambda *a, **k: A.el("skull", *a, fr=H, sig=0.03, **k)
    s("head", (0, 0.03, 0.0), (0.165, 0.175, 0.165), 0.06)
    s("head", (0.062, 0.125, -0.005), (0.088, 0.085, 0.105), 0.05, mirror=True)  # twin domes
    s("head", (0, 0.02, 0.085), (0.110, 0.115, 0.095), 0.06)
    s("head", (0.090, -0.075, 0.02), (0.070, 0.095, 0.095), 0.05, mirror=True)  # cheeks
    s("head", (0.082, -0.085, 0.110), (0.040, 0.060, 0.050), 0.04, mirror=True)  # tusk sockets
    s("head", (0.112, 0.035, 0.085), (0.030, 0.026, 0.045), 0.03, mirror=True)  # brow
    A.group("trunk", 0.06)
    A.rc("trunk", "head", (0, 0.90, 0.70), K[0], 0.105, KR[0], 0.03, sig=0.03)
    for i in range(9):
        A.rc("trunk", f"trunk{i+1}", K[i], K[i + 1], KR[i], KR[i + 1], 0.012, sq=(1.0, 1, 1), sig=0.02, tag="trunk")
    A.el("trunk", "trunk9", (0, 0.168, 1.022), (0.016, 0.020, 0.024), 0.02, rot=rx(-30), tag="trunk")  # finger at the tip
    A.group("jaw", 0.035)
    A.rc("jaw", "jaw", (0, -0.01, 0.0), (0, -0.025, 0.085), 0.062, 0.040, 0.03, fr=J, sig=0.012)
    A.rc("jaw", "jaw", (0, -0.025, 0.085), (0, -0.020, 0.150), 0.038, 0.016, 0.03, fr=J, sig=0.012, tag="lip")
    A.group("mcut", 0.02, op=1)
    A.el("mcut", "head", H.p((0, -0.128, 0.115)), (0.050, 0.020, 0.075), 0.01, rot=rx(20))
    A.group("eL", 0.03, mirror=True)
    E = Frame(H.p((0.150, 0.03, -0.06)), H.R @ ry(38))
    A.el("eL", "earL", (0.02, 0.01, 0), (0.05, 0.10, 0.022), 0.03, fr=E, mirror=True, tag="ear")
    A.el("eL", "earTipL", (0.105, -0.02, 0.0), (0.120, 0.155, 0.016), 0.03, rot=rz(8), fr=E, mirror=True, tag="ear")
    A.el("eL", "earTipL", (0.125, -0.135, 0.0), (0.070, 0.095, 0.014), 0.04, rot=rz(18), fr=E, mirror=True, tag="ear")
    A.rc("eL", "earTipL", (0.02, 0.115, -0.004), (0.17, 0.105, -0.012), 0.016, 0.015, 0.03, fr=E, mirror=True, tag="ear")
    EP = H.p((0.1235, 0.004, 0.108))
    ED = H.d(np.array([0.80, 0.02, 0.60]))
    ED /= np.linalg.norm(ED)
    A.group("eyeL", 0.010, op=1, mirror=True)
    A.el("eyeL", "head", EP, (0.0285,) * 3, 0.01, mirror=True)
    A.group("nosL", 0.004, op=1, mirror=True)
    A.rc("nosL", "trunk9", (0.0125, 0.137, 1.012), (0.0125, 0.139, 1.05), 0.0105, 0.011, 0.005, mirror=True)
    A.build((-0.46, -0.012, -0.80), (0.46, 1.24, 1.10), 0.0068, 21000, zoom=[(0.50, 0.95, 1.35)], it=6)
    v = A.v
    Hl = (v - H.o) @ H.R
    Jl = (v - J.o) @ J.R
    nJ = A.n @ J.R
    g = A.grp
    tg = A.tag
    isJ = g == "jaw"
    isE = np.isin(g, ["eL", "eR"])
    mouth = (
        (isJ & (nJ[:, 1] > 0.45) & (Jl[:, 2] > 0.0) & (Jl[:, 2] < 0.135) & (np.abs(Jl[:, 0]) < 0.03))
        | (blob(v, H.p((0, -0.118, 0.10)), (0.045, 0.03, 0.06)) > 0.45) & (A.n[:, 1] < -0.3) & (np.abs(v[:, 0]) < 0.045)
    ).astype(float)
    mouth = A.smooth(mouth, 2)
    p = ss(0.45, 0.05, v[:, 1]) * 0.6 + (noise(v, 5, 3, 3) - 0.5) * 0.9 + 0.15
    p = A.smooth(np.clip(p, 0, 1), 2)
    # freckled pink on ears, trunk and face, as on Asian elephants
    pk = np.zeros(len(v))
    fr = noise(v, 16, 9, 2)
    pk += isE * ss(0.12, 0.30, np.abs(v[:, 0]) - 0.0) * 0.55 * ss(0.95, 0.72, v[:, 1])
    pk += (
        0.45 * blob(Hl, (0, -0.03, 0.17), (0.08, 0.13, 0.09))
        + (g == "trunk") * ss(0.55, 0.80, v[:, 1]) * 0.45 * (A.n[:, 2] > 0)
        + (g == "trunk") * ss(0.30, 0.12, v[:, 1]) * 0.45
    )
    pk = np.clip(pk * (ss(0.38, 0.62, fr) * 1.25), 0, 0.55)
    pk = A.smooth(pk, 1)
    eyeD = np.minimum(np.linalg.norm(v - EP, axis=1), np.linalg.norm(v - EP * [-1, 1, 1], axis=1))
    dark = np.maximum(ss(0.038, 0.031, eyeD) * 0.9, np.where(tg == "tuft", 0.9, 0))
    nos = np.minimum(np.linalg.norm(v - [0.0125, 0.138, 1.028], axis=1), np.linalg.norm(v - [-0.0125, 0.138, 1.028], axis=1))
    dark = np.maximum(dark, ss(0.018, 0.011, nos) * 0.9)
    nail = np.where(tg == "nail", 1.0, 0)
    hz = (0, -0.3, -1)

    def dirs(n):
        return (0, -1, -0.2) if n[:5] in ("trunk",) else (0, -0.4, -1)

    A.info.update(kind="elephant", fur=0, headR=H.R.tolist(), headO=H.o.tolist(), jawOpen=JO, jawShut=20, eye=dict(r=0.0275))
    X = A.extra
    X(type="eye", bone="head", pos=EP, dir=ED, r=0.0275, side=1, mirror=True)
    X(
        type="tusk",
        bone="head",
        path=[
            H.p(q).tolist()
            for q in [(0.082, -0.115, 0.120), (0.092, -0.185, 0.165), (0.098, -0.225, 0.225), (0.098, -0.232, 0.280)]
        ],
        r0=0.021,
        r1=0.0015,
        mirror=True,
    )
    X(type="tongue", bone="jaw", pos=J.p((0, 0.012, 0.075)), R=J.R, s=(0.024, 0.012, 0.062))
    X(type="mouth", bone="head", pos=H.p((0, -0.13, 0.13)))
    Z = A.zone
    Z("head", "head", H.p((0, 0.08, 0.03)), 0.20)
    Z("head", "head", H.p((0, -0.06, 0.05)), 0.17)
    Z("ear", "earTipL", E.p((0.10, -0.03, 0)), 0.16, True)
    for i in range(9):
        Z("nose" if i > 5 else "trunk", f"trunk{i+1}", (np.array(K[i]) + K[i + 1]) / 2, KR[i] + 0.028)
    Z("back", "chest", (0, 0.80, 0.16), 0.21)
    Z("back", "spine", (0, 0.80, -0.12), 0.23)
    Z("back", "pelvis", (0, 0.78, -0.38), 0.22)
    Z("belly", "belly", (0, 0.56, -0.02), 0.27)
    Z("chest", "chest", (0, 0.54, 0.36), 0.16)
    Z("leg", "foreL", (0.148, 0.34, 0.30), 0.12, True)
    Z("leg", "cannL", (0.145, 0.16, 0.32), 0.10, True)
    Z("leg", "ffootL", (0.145, 0.05, 0.34), 0.11, True)
    Z("leg", "shinL", (0.148, 0.32, -0.40), 0.13, True)
    Z("leg", "hockL", (0.145, 0.14, -0.44), 0.10, True)
    Z("leg", "hfootL", (0.145, 0.05, -0.42), 0.11, True)
    for i in range(4):
        Z("tail", f"tail{i+1}", (np.array(T[i]) + T[i + 1]) / 2, 0.075)
    look = dict(base="#8f8c8a", second="#6d6a6c", pink="#c9a196", dark="#4a413c", mouth="#b9686a")
    A.base(look["base"])
    A.pat = p
    A.fur = np.zeros(len(v)) if "elephant" == "elephant" else fur
    A.paint(ss(0.25, 0.75, pk), look["pink"], 0.8)
    A.paint(nail, "#c9b8a0")
    A.bump = np.where(nail > 0.5, 0, 1.0) * (1 - 0.0 * pk)
    A.paint(ss(0.3, 0.7, dark), look["dark"])
    A.paint(ss(0.25, 0.7, mouth), look["mouth"])
    np_dark = np.clip(np.maximum(dark, np.maximum(mouth, 0)), 0, 1)
    A.pat = A.pat * (1 - ss(0.2, 0.6, np.maximum(np_dark, 0)))
    A.gloss = mouth * 0.7
    return A, flow(A, dirs)


ANIMALS = dict(elephant=elephant)

"""A grey wolf, made from the fox. The worked example in references/sculpt.md.

python3 sculpt/build.py examples/wolf.py
python3 tools/preview.py wolf --like fox
"""

import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sculpt"))
from kit import *
from cats import headmasks, W


def wolf():
    A = Beast(
        "wolf",
        grain=430,
        deep=0.45,
        edge=0.25,
        rough=0.8,
        lid="#1d1310",
        iris="#c9a24a",
        iris2="#7a5a1e",
        white="#3a2a1e",
        pupil="round",
        tongue="#e0838c",
        second="#1b1412",
        spec=0.75,
        claw="#1d1613",
    )
    spine(A, (0.79, -0.36), (0.81, -0.14), (0.69, -0.05), (0.81, 0.10), (0.86, 0.32), (0.97, 0.44), (1.06, 0.53))
    A.group("body", 0.05)
    b = lambda *a, **k: A.el("body", *a, **k)
    b("chest", (0, 0.755, 0.18), (0.138, 0.205, 0.215), 0.09)  # deeper than the fox
    b("spine", (0, 0.785, -0.05), (0.124, 0.142, 0.26), 0.11)
    b("belly", (0, 0.725, -0.13), (0.108, 0.120, 0.20), 0.09)
    b("pelvis", (0, 0.785, -0.36), (0.112, 0.120, 0.17), 0.09)
    A.rc("body", "pelvis", (0, 0.86, -0.40), (0, 0.875, 0.20), 0.040, 0.050, 0.08, bone2="chest")
    b("chest", (0, 0.72, 0.30), (0.095, 0.135, 0.10), 0.08)
    b("chest", (0.085, 0.77, 0.23), (0.048, 0.125, 0.085), 0.06, mirror=True)
    A.rc("body", "chest", (0, 0.82, 0.25), (0, 0.98, 0.46), 0.140, 0.112, 0.09, sq=(0.9, 1, 1), bone2="neck1")
    A.rc("body", "neck1", (0, 0.95, 0.44), (0, 1.06, 0.55), 0.112, 0.100, 0.08, bone2="neck2")
    front(
        A,
        (0.090, 0.72, 0.30),
        (0.090, 0.53, 0.21),
        (0.082, 0.175, 0.245),
        (0.082, 0.060, 0.255),
        (0.072, 0.052, 0.036, 0.035, 0.035),
        paw,
        s=1.05,
    )
    hind(
        A,
        (0.08, 0.78, -0.40),
        (0.102, 0.52, -0.27),
        (0.088, 0.265, -0.50),
        (0.088, 0.06, -0.465),
        (0.092, 0.062, 0.034, 0.034),
        paw,
        th=(0.068, 0.155, 0.14),
        s=1.0,
    )
    tail(
        A,
        [
            (0, 0.84, -0.52),
            (0, 0.78, -0.64),
            (0, 0.68, -0.74),
            (0, 0.57, -0.81),
            (0, 0.46, -0.86),
            (0, 0.37, -0.91),
            (0, 0.31, -0.97),
        ],
        [0.040, 0.054, 0.066, 0.070, 0.064, 0.048, 0.020],
    )
    B = HeadB(A, (0, 1.115, 0.610), 9, 1.12, jp=(0, -0.050, 0.012), jo=18, shut=22)
    B.el((0, 0.018, 0.0), (0.112, 0.095, 0.112))
    B.el((0, 0.045, 0.050), (0.080, 0.055, 0.075))
    B.rc((0, -0.004, 0.085), (0, -0.018, 0.262), 0.060, 0.036, sq=(1, 0.95, 1))
    B.el((0.062, -0.030, 0.030), (0.052, 0.048, 0.070), 0.04, mirror=True)
    B.el((0.022, -0.032, 0.215), (0.026, 0.022, 0.050), 0.02, mirror=True)
    B.nose((0, -0.002, 0.292), (0.0255, 0.020, 0.018))
    B.nostril((0.012, -0.003, 0.308), (0.0060, 0.0055, 0.010))
    B.jrc((0.034, -0.024, 0.02), (0.012, -0.022, 0.210), 0.029, 0.018)
    B.jel((0, -0.021, 0.216), (0.023, 0.016, 0.026))
    B.cheek((0, -0.042, 0.05), (0.055, 0.038, 0.05))
    B.ear(
        (0.070, 0.075, -0.015),
        rz(-16) @ ry(16),
        [("earL", (0, 0.045, 0), (0.044, 0.074, 0.022)), ("earL", (0.002, 0.092, -0.002), (0.022, 0.038, 0.013))],
        inner=[((0, 0.050, 0.022), (0.029, 0.056, 0.022))],
    )
    B.eye((0.0510, 0.028, 0.102), (0.42, 0.08, 0.90), 0.0190)
    B.tongue((0, -0.008, 0.125), (0.017, 0.006, 0.085))
    B.mouth((0, -0.048, 0.23))
    B.tooth([(0.016, -0.040, 0.235), (0.0165, -0.052, 0.237), (0.015, -0.062, 0.234)], 0.0045)
    B.whiskers((0.028, -0.028, 0.235), [(10, 0.006, 1.0), (-2, 0.0, 1.1), (-14, -0.008, 1.0)], 0.12, "#1d1613")
    A.build((-0.28, -0.012, -1.10), (0.28, 1.46, 1.06), 0.0066, 26000, zoom=[(0.46, 1.02, 1.7)])
    headmasks(A)
    A.topy = 0.86
    v = A.v
    h = A.h
    ax = np.abs(v[:, 0])
    n1 = noise(v, 5, 5, 2) - 0.5
    A.base("#8d857a")
    grey = noise(v * [1, 1, 0.5], 11, 9, 3) - 0.5  # broken up along the body, the way guard hairs lie
    # dark along the spine only: by height alone, the raised neck came out as a black collar
    A.paint(ss(0.80, 0.93, v[:, 1] + grey * 0.16) * ss(0.125, 0.045, ax + grey * 0.05) * (~A.hd), "#3a3632", 0.85)
    A.paint(blob(v, (0, 0.88, 0.56), (0.11, 0.16, 0.12)) * 1.3, "#ddd3c3")
    A.paint(ss(0.72, 0.58, v[:, 1] + grey * 0.10), "#cfc4b2", 0.75)
    A.paint(blob(v, (0, 0.66, 0.36), (0.10, 0.22, 0.13)) * 1.5, "#ddd3c3")
    A.paint(A.hd * ss(0.02, 0.06, h[:, 1] + grey * 0.03), "#5e564d", 0.7)
    A.paint(A.hd * ss(-0.004, -0.030, h[:, 1] + 0.10 * np.abs(h[:, 0]) - 0.05 * (h[:, 2] - 0.1)), "#ece4d6")
    A.paint(
        A.hd * blob(np.abs(h) * [1, 0, 1] + h * [0, 1, 0], (0.032, 0.062, 0.100), (0.020, 0.014, 0.022)) * 1.3, "#e6dccb", 0.8
    )
    A.paint(A.hd * blob(h, (0, 0.020, 0.20), (0.022, 0.022, 0.10)), "#6a5a48", 0.8)
    A.paint(A.isJ, "#e9e1d3")
    tl = A.on("tail")
    A.paint(tl * ss(0.42, 0.33, v[:, 1] + n1 * 0.05), "#24211f", 0.9)
    A.paint(A.isE * (~A.inner), "#6b5b49", 0.8)
    A.paint(A.inner, "#cbbda8", 0.95)
    A.fur = np.full(A.N, 0.52)
    A.setfur(A.hd, 0.30)
    A.fur *= 1 - 0.70 * np.where(A.hd, ss(0.05, 0.20, h[:, 2]), 0)
    A.setfur(ss(0.55, 0.32, v[:, 1]) * (~tl), 0.12)
    A.setfur(tl, 0.8)
    A.setfur(blob(v, (0, 0.86, 0.42), (0.24, 0.24, 0.17)), 1.0)  # the ruff
    A.setfur(A.isE, 0.22)
    A.setfur(A.hd * blob(np.abs(h) * [1, 0, 1] + h * [0, 1, 0], (0.105, -0.03, -0.01), (0.05, 0.05, 0.06)), 0.75)
    A.fur = A.smooth(A.fur, 4)
    A.info["fur"] = 0.068
    finish_face(A, nose="#15100f", mouth="#8a3f46", rimw=1.35)
    return A


def finished():
    A = wolf()
    quadzones(A, nose=0.06)  # where a touch lands
    return A, flow(A, std_dirs(A, tail=(0, -0.9, -0.45), ear=(0.2, 1, -0.2)))  # which way the hair lies


ANIMALS = dict(wolf=finished)

"""The base: smooth-blended primitives on bones, and the maths around them (frames, noise, hair direction)."""

import ctypes, json, os, shutil, struct, subprocess
import numpy as np
from skimage.measure import marching_cubes
import fast_simplification as fs
from scipy import sparse


def _field():
    """compiles field.c the first time it is needed"""
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "field.c")
    lib = os.path.join(here, "field.so")
    if not os.path.exists(lib) or os.path.getmtime(lib) < os.path.getmtime(src):
        cc = os.environ.get("CC") or shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")
        if not cc:
            raise SystemExit("A C compiler is needed once, to build sculpt/field.c (Mac: xcode-select --install).")
        base = [cc, "-O3", "-shared", "-fPIC", src, "-o", lib, "-lm"]
        if subprocess.run(base + ["-fopenmp"], capture_output=True).returncode:
            subprocess.run(base, check=True)
    return ctypes.CDLL(lib)


L = _field()
PR = np.dtype(
    [
        ("type", "i4"),
        ("group", "i4"),
        ("op", "i4"),
        ("pad", "i4"),
        ("c", "f8", 3),
        ("M", "f8", 9),
        ("b", "f8", 3),
        ("r0", "f8"),
        ("r1", "f8"),
        ("rad", "f8", 3),
        ("ds", "f8"),
        ("k", "f8"),
    ]
)
GR = np.dtype([("op", "i8"), ("k", "f8")])
V = lambda *a: np.array(a, float)


def rx(a):
    a = np.radians(a)
    c, s = np.cos(a), np.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def ry(a):
    a = np.radians(a)
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rz(a):
    a = np.radians(a)
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


MX = np.diag([-1.0, 1, 1])


def flip(n):
    return n[:-1] + "R" if n and n.endswith("L") else n


class Frame:
    def __init__(s, o=(0, 0, 0), R=np.eye(3)):
        s.o = np.array(o, float)
        s.R = np.array(R, float)

    def p(s, v):
        return s.o + s.R @ np.array(v, float)

    def d(s, v):
        return s.R @ np.array(v, float)

    def sub(s, o, R):
        return Frame(s.p(o), s.R @ R)


class Animal:
    def __init__(s, name):
        s.name = name
        s.bones = []
        s.prims = []
        s.meta = []
        s.groups = []
        s.gidx = {}
        s.extras = []
        s.zones = []
        s.info = {}

    def bone(s, name, parent, pos, mirror=False):
        s.bones.append((name, parent, np.array(pos, float)))
        if mirror:
            s.bones.append((flip(name), flip(parent), np.array(pos, float) * [-1, 1, 1]))

    def bp(s, name):
        return next(b[2] for b in s.bones if b[0] == name)

    def group(s, name, k=0.05, op=0, mirror=False):
        for n in ([name, flip(name)] if mirror else [name]):
            s.gidx[n] = len(s.groups)
            s.groups.append((op, k))

    def _add(s, typ, group, bone, c, Minv, b, r0, r1, rad, ds, k, op, bone2, sig, tag):
        s.prims.append((typ, s.gidx[group], op, 0, c, Minv.ravel(), b, r0, r1, rad, ds, k))
        s.meta.append(dict(bone=bone, bone2=bone2, op=op, sig=sig, tag=tag, group=group))

    def rc(s, group, bone, a, b, ra, rb, k=0.05, sq=(1, 1, 1), fr=None, mirror=False, bone2=None, op=0, sig=0.03, tag=""):
        fr = fr or Frame()
        a = fr.p(a)
        b = fr.p(b)
        S = np.diag(1 / np.array(sq, float))
        M = S @ fr.R.T
        s._add(1, group, bone, a, M, M @ (b - a), ra, rb, (1, 1, 1), min(sq), k, op, bone2, sig, tag)
        if mirror:
            R2 = MX @ fr.R @ MX
            M = S @ R2.T
            a2 = MX @ a
            b2 = MX @ b
            s._add(
                1,
                flip(group),
                flip(bone),
                a2,
                M,
                M @ (b2 - a2),
                ra,
                rb,
                (1, 1, 1),
                min(sq),
                k,
                op,
                flip(bone2) if bone2 else None,
                sig,
                tag,
            )

    def el(s, group, bone, c, r, k=0.05, rot=np.eye(3), fr=None, mirror=False, op=0, sig=0.03, tag=""):
        fr = fr or Frame()
        c = fr.p(c)
        R = fr.R @ rot
        s._add(0, group, bone, c, R.T, (0, 0, 0), 0, 0, r, 1, k, op, None, sig, tag)
        if mirror:
            s._add(0, flip(group), flip(bone), MX @ c, (MX @ R @ MX).T, (0, 0, 0), 0, 0, r, 1, k, op, None, sig, tag)

    def extra(self, **kw):
        mirror = kw.pop("mirror", False)
        kw = {k: (v.tolist() if isinstance(v, np.ndarray) else v) for k, v in kw.items()}
        self.extras.append(kw)
        if mirror:
            m = json.loads(json.dumps(kw))
            m["bone"] = flip(m["bone"])
            m["side"] = -1

            def fx(p):
                return [-p[0], p[1], p[2]]

            for key in ("pos", "dir", "up"):
                if key in m:
                    m[key] = fx(m[key])
            if "path" in m:
                m["path"] = [fx(p) for p in m["path"]]
            if "R" in m:
                m["R"] = (MX @ np.array(m["R"]) @ MX).tolist()
            self.extras.append(m)

    def zone(s, name, bone, pos, r, mirror=False):
        pos = np.array(pos, float)
        s.zones.append(dict(name=name, bone=bone, pos=pos.round(4).tolist(), r=r))
        if mirror:
            s.zones.append(dict(name=name, bone=flip(bone), pos=(pos * [-1, 1, 1]).round(4).tolist(), r=r))

    def compile(s):
        s.P = np.array(s.prims, dtype=PR)
        s.G = np.array(s.groups, dtype=GR)

    def f(s, X):
        X = np.ascontiguousarray(X, float)
        o = np.empty(len(X))
        L.field(
            s.P.ctypes.data_as(ctypes.c_void_p),
            len(s.P),
            s.G.ctypes.data_as(ctypes.c_void_p),
            len(s.G),
            X.ctypes.data_as(ctypes.c_void_p),
            ctypes.c_long(len(X)),
            o.ctypes.data_as(ctypes.c_void_p),
        )
        return o

    def D(s, X):
        X = np.ascontiguousarray(X, float)
        o = np.empty((len(X), len(s.P)))
        L.dists(
            s.P.ctypes.data_as(ctypes.c_void_p),
            len(s.P),
            X.ctypes.data_as(ctypes.c_void_p),
            ctypes.c_long(len(X)),
            o.ctypes.data_as(ctypes.c_void_p),
        )
        return o

    def grad(s, X, e=0.003):
        g = np.stack([s.f(X + e * np.eye(3)[i]) - s.f(X - e * np.eye(3)[i]) for i in range(3)], 1)
        return g / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-9)

    def smooth(s, x, it=4, a=0.6):
        for _ in range(it):
            x = (1 - a) * x + a * (s.adj @ x)
        return x

    def skin(s, it=5):
        names = [b[0] for b in s.bones]
        ix = {n: i for i, n in enumerate(names)}
        D = s.D(s.v)
        add = [i for i, m in enumerate(s.meta) if m["op"] == 0]
        D = D[:, add]
        meta = [s.meta[i] for i in add]
        best = D.argmin(1)
        sig = np.array([m["sig"] for m in meta])[best]
        w = np.exp(-(D - D.min(1, keepdims=True)) / sig[:, None])
        W = np.zeros((len(s.v), len(names)))
        for j, m in enumerate(meta):
            if m["bone2"]:
                p = s.P[add[j]]
                M = p["M"].reshape(3, 3)
                q = (s.v - p["c"]) @ M.T
                t = np.clip(q @ p["b"] / (p["b"] @ p["b"]), 0, 1)
                t = t * t * (3 - 2 * t)
                W[:, ix[m["bone"]]] += w[:, j] * (1 - t)
                W[:, ix[m["bone2"]]] += w[:, j] * t
            else:
                W[:, ix[m["bone"]]] += w[:, j]
        W /= W.sum(1, keepdims=True)
        s.best = np.array(add)[best]
        s.tag = np.array([s.meta[i]["tag"] for i in s.best])
        s.grp = np.array([s.meta[i]["group"] for i in s.best])
        s.W0 = W.copy()
        W = s.smooth(W, it, 0.55)
        o = np.argsort(-W, axis=1)[:, :4]
        ww = np.take_along_axis(W, o, 1)
        ww /= ww.sum(1, keepdims=True)
        s.si = o
        s.sw = ww


def noise(X, f, seed=0, octs=3):
    """smooth value noise, about 0..1"""
    r = np.random.default_rng(seed)
    T = r.random((32, 32, 32))
    out = 0
    amp = 1
    tot = 0
    for o in range(octs):
        q = X * f * 2**o + o * 7.3
        i = np.floor(q).astype(int)
        u = q - i
        u = u * u * (3 - 2 * u)
        a = 0
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1):
                    a = a + T[(i[:, 0] + dx) % 32, (i[:, 1] + dy) % 32, (i[:, 2] + dz) % 32] * np.where(
                        dx, u[:, 0], 1 - u[:, 0]
                    ) * np.where(dy, u[:, 1], 1 - u[:, 1]) * np.where(dz, u[:, 2], 1 - u[:, 2])
        out = out + amp * a
        tot += amp
        amp *= 0.5
    return out / tot


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def blob(X, c, r):
    return np.exp(-(((X - np.array(c)) / np.array(r)) ** 2).sum(1))


def flow(A, dirs):
    """hair direction: per-bone directions mixed by skin weight, laid flat on the surface"""
    names = [b[0] for b in A.bones]
    D = np.array([dirs(n) for n in names], float)
    c = A.W0 @ D
    c -= np.einsum("ij,ij->i", c, A.n)[:, None] * A.n
    c = np.stack([A.smooth(c[:, i], 6) for i in range(3)], 1)
    return c / (np.linalg.norm(c, axis=1, keepdims=True) + 1e-6)

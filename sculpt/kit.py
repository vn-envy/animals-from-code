"""The kit: turns a list of primitives into a skinned, painted, furred animal, and holds the body parts that animals share."""

from sculpt import *
from scipy.spatial import cKDTree
import base64


def C(h):
    h = h.lstrip("#")
    return np.array([int(h[i : i + 2], 16) / 255 for i in (0, 2, 4)])


unit = lambda d: np.array(d, float) / np.linalg.norm(d)


class Beast(Animal):
    def __init__(s, name, fam="quad", **look):
        super().__init__(name)
        s.look = look
        s.info = dict(kind=name, fam=fam, fur=0)
        s.eyesAt = []
        s.hair = []
        s.H = None
        s.J = None

    # ---- meshing with optional surface relief ----
    def build(s, lo, hi, h=0.0068, tris=24000, zoom=None, disp=None, it=5):
        s.compile()
        lo = np.array(lo, float)
        n = np.ceil((np.array(hi) - lo) / h).astype(int) + 1
        out = np.empty(n, np.float32)
        vp = ctypes.c_void_p
        L.grid(
            s.P.ctypes.data_as(vp),
            len(s.P),
            s.G.ctypes.data_as(vp),
            len(s.G),
            lo.ctypes.data_as(vp),
            ctypes.c_double(h),
            int(n[0]),
            int(n[1]),
            int(n[2]),
            out.ctypes.data_as(vp),
        )
        v, t, _, _ = marching_cubes(out, 0.0)
        v = v * h + lo
        A = sparse.coo_matrix((np.ones(len(t) * 3), (t[:, [0, 1, 2]].ravel(), t[:, [1, 2, 0]].ravel())), shape=(len(v),) * 2)
        nc, lab = sparse.csgraph.connected_components(A, directed=False)
        if nc > 1:
            cnt = np.bincount(lab)
            keep = np.argmax(cnt)
            big = np.sort(cnt)[::-1][1]
            if big > 400:
                print("  !! dropped a loose piece of", big, "points near", v[lab == np.argsort(cnt)[-2]].mean(0).round(2))
            t = t[lab[t[:, 0]] == keep]
            u, inv = np.unique(t, return_inverse=True)
            v = v[u]
            t = inv.reshape(-1, 3)
        if disp is not None:
            gn = s.grad(v, h * 0.6)
            v = v + gn * disp(v, gn)[:, None]

        def warp(v):
            zc = zoom[0][3] if len(zoom[0]) > 3 else 0.6
            zs = np.linspace(lo[2] - 0.1, hi[2] + 0.1, 4000)
            g = np.ones_like(zs)
            for q in zoom:
                w = 0.06
                g = np.maximum(
                    g, 1 + (q[2] - 1) * (1 / (1 + np.exp(-(zs - q[0]) / w * 4))) * (1 / (1 + np.exp((zs - q[1]) / w * 4)))
                )
            F = np.concatenate([[0], np.cumsum((g[1:] + g[:-1]) / 2 * np.diff(zs))])
            return zc, zs, g, F

        vv = v
        if zoom:
            zc, zs, g, F = warp(v)
            gg = np.interp(v[:, 2], zs, g)
            vv = np.stack([v[:, 0] * gg, (v[:, 1] - zc) * gg, np.interp(v[:, 2], zs, F)], 1)
        vo, to = fs.simplify(vv.astype(np.float32), t.astype(np.int32), target_count=tris, agg=3)
        vo = vo.astype(float)
        if zoom:
            z = np.interp(vo[:, 2], F, zs)
            gg = np.interp(z, zs, g)
            vo = np.stack([vo[:, 0] / gg, vo[:, 1] / gg + zc, z], 1)
        if disp is None:
            for _ in range(3):
                d = s.f(vo)
                vo -= np.clip(d, -h, h)[:, None] * s.grad(vo, h * 0.5) * 0.9
            nn = s.grad(vo, h * 0.6)
        else:
            fn = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
            vn = np.zeros_like(v)
            for k in range(3):
                np.add.at(vn, t[:, k], fn)
            vn /= np.linalg.norm(vn, axis=1, keepdims=True) + 1e-12
            if (vn * s.grad(v[:], h)).sum(1).mean() < 0:
                vn = -vn
            _, ix = cKDTree(v).query(vo, k=3)
            nn = vn[ix].mean(1)
            nn /= np.linalg.norm(nn, axis=1, keepdims=True)
        s.v = vo
        s.n = nn
        s.t = to
        fn = np.cross(vo[to[:, 1]] - vo[to[:, 0]], vo[to[:, 2]] - vo[to[:, 0]])
        if (np.einsum("ij,ij->i", fn, nn[to[:, 0]]) < 0).mean() > 0.5:
            s.t = to[:, ::-1]
        a = s.t
        N = len(vo)
        W = sparse.coo_matrix(
            (np.ones(a.size * 2), (np.r_[a.ravel(), a[:, [1, 2, 0]].ravel()], np.r_[a[:, [1, 2, 0]].ravel(), a.ravel()])),
            shape=(N, N),
        ).tocsr()
        W.data[:] = 1
        s.adj = sparse.diags(1 / np.maximum(np.asarray(W.sum(1)).ravel(), 1)) @ W
        gn = s.grad(vo, h * 0.8)
        ao = np.zeros(N)
        tot = 0
        for d, w in ((0.015, 1.0), (0.04, 0.9), (0.09, 0.7), (0.18, 0.5)):
            ao += w * np.clip((d - s.f(vo + gn * d)) / d, 0, 1)
            tot += w
        s.ao = np.clip(1 - ao / tot * 1.15, 0, 1)
        th = np.full(N, 0.12)
        for d in (0.09, 0.065, 0.045, 0.032, 0.022, 0.014):
            th = np.where(s.f(vo - gn * d) > 0, d, th)
        s.thin = s.smooth(ss(0.075, 0.018, th), 2)
        s.skin(it)
        s.N = N
        s.fur = np.zeros(N)
        s.gloss = np.zeros(N)
        s.bump = np.zeros(N)
        s.pat = np.zeros(N)
        s.col = np.ones((N, 3)) * 0.7
        if s.H is not None:
            s.Hl = (vo - s.H.o) @ s.H.R
            s.nH = nn @ s.H.R
        if s.J is not None:
            s.Jl = (vo - s.J.o) @ s.J.R
            s.nJ = nn @ s.J.R
        s.eyeD = np.full(N, 9.0)
        for p in s.eyesAt:
            s.eyeD = np.minimum(s.eyeD, np.minimum(np.linalg.norm(vo - p, axis=1), np.linalg.norm(vo - p * [-1, 1, 1], axis=1)))
        print(s.name, "verts", N, "tris", len(s.t))

    def on(s, *tags):
        return np.isin(s.tag, tags)

    def grpin(s, *g):
        return np.isin(s.grp, g)

    def bw(s, *names):
        ns = [b[0] for b in s.bones]
        return s.W0[:, [ns.index(n) for n in names]].sum(1)

    def base(s, h):
        s.col = np.tile(C(h), (s.N, 1))

    def paint(s, m, h, k=1.0, soft=0):
        m = np.clip(np.asarray(m, float) * k, 0, 1)
        if soft:
            m = s.smooth(m, soft)
        s.col = s.col * (1 - m[:, None]) + C(h) * m[:, None]

    def shade(s, m, f):
        m = np.clip(np.asarray(m, float), 0, 1)[:, None]
        s.col = np.clip(s.col * (1 - m + m * f), 0, 1)

    def setfur(s, m, val, soft=0):
        m = np.clip(np.asarray(m, float), 0, 1)
        m = s.smooth(m, soft) if soft else m
        s.fur = s.fur * (1 - m) + val * m

    def mouthmask(s, up=("skull", "cheekfill", "nose"), lo=("jaw",), maxd=0.10, soft=1):
        """points that face the other half of the mouth across the gap"""
        u = s.grpin(*up)
        j = s.grpin(*lo)
        m = np.zeros(s.N)
        idx = np.where(u | j)[0]
        if not len(idx):
            return m
        gi = [s.gidx[g] for g in up if g in s.gidx], [s.gidx[g] for g in lo if g in s.gidx]
        P = s.P
        hit = np.zeros(len(idx), bool)
        for d in np.arange(0.012, maxd, 0.009):
            X = s.v[idx] + s.n[idx] * d
            D = s.D(X)
            gr = P["group"]
            add = P["op"] == 0
            du = D[:, np.isin(gr, gi[0]) & add].min(1)
            dj = D[:, np.isin(gr, gi[1]) & add].min(1)
            hit |= np.where(u[idx], dj < 0.002, du < 0.002)
        m[idx] = hit
        return s.smooth(m, soft) if soft else m

    # ---- parts ----
    def eye(s, H, pos, dir, r, carve=1.035, bone="head", mirror=True, k=0.009):
        p = H.p(pos)
        d = unit(H.d(unit(dir)))
        g = f"eye{len(s.eyesAt)}L"
        s.group(g, k, op=1, mirror=mirror)
        s.el(g, bone, p, (r * carve,) * 3, 0.01, mirror=mirror)
        s.eyesAt.append(p)
        s.eyeR = r
        s.extra(type="eye", bone=bone, pos=p, dir=d, r=r, side=1, mirror=mirror)

    def strands(s, mask, n, length, dirf, col, width=0.006, seed=1, droop=0.5, jitter=0.18, lenj=0.3, colj=0.12, sink=0.004):
        """long hair: mask weights where roots go; dirf(v,n)->direction; length and col may be arrays per vertex"""
        r = np.random.default_rng(seed)
        a = s.t
        ar = np.linalg.norm(np.cross(s.v[a[:, 1]] - s.v[a[:, 0]], s.v[a[:, 2]] - s.v[a[:, 0]]), axis=1)
        w = ar * np.asarray(mask)[a].mean(1)
        f = r.choice(len(a), n, p=w / w.sum())
        b = r.dirichlet((1, 1, 1), n)
        q = lambda x: np.einsum("ij,ij...->i...", b, np.asarray(x)[a[f]])
        p = q(s.v)
        nn = q(s.n)
        D = np.asarray(dirf(p, nn), float)
        D = D + r.normal(size=(n, 3)) * jitter
        D /= np.linalg.norm(D, axis=1, keepdims=True)
        Ln = (q(np.full(s.N, length) if np.isscalar(length) else length)) * (1 + r.uniform(-lenj, lenj, n))
        cc = q(np.tile(C(col), (s.N, 1)) if isinstance(col, str) else col) * (1 + r.uniform(-colj, colj, (n, 1)))
        dom = np.argmax(b, 1)
        vi = a[f][np.arange(n), dom]
        s.hair.append(
            dict(
                p=p - nn * sink,
                d=D,
                l=Ln,
                c=np.clip(cc, 0, 1),
                si=s.si[vi],
                sw=s.sw[vi],
                w=np.full(n, width) * (1 + r.uniform(-0.3, 0.3, n)),
                g=np.full(n, droop),
            )
        )

    def write(s, comb, path):
        """packs everything into one file (see references/format.md)"""
        lo = s.v.min(0)
        sc = (s.v.max(0) - lo).max()
        N = s.N
        q8 = lambda x: np.round(np.clip(x, 0, 1) * 255).astype("u1")
        s7 = lambda x: np.round(np.clip(x, -1, 1) * 127).astype("i1")
        pos = np.zeros((N, 4), "<u2")
        pos[:, :3] = np.round((s.v - lo) / sc * 65535)
        pos[:, 3] = np.round(s.ao * 65535)
        nr = np.c_[s7(s.n), s7(s.bump)[:, None]]
        cb = np.c_[s7(comb), s7(s.gloss)[:, None]]
        sw = np.round(s.sw * 255).astype(int)
        sw[:, 0] += 255 - sw.sum(1)
        ext = np.c_[q8(s.fur), q8(s.thin), q8(getattr(s, "aux", np.zeros(N))), np.zeros(N, "u1")]
        s.info["look"] = s.look
        if s.H is not None:
            s.info["headO"] = s.H.o.tolist()
        hb = b""
        nh = 0
        if s.hair:
            h = {k: np.concatenate([x[k] for x in s.hair]) for k in s.hair[0]}
            nh = len(h["p"])
            hl = float(h["l"].max())
            hw = float(h["w"].max())
            s.info["hair"] = dict(n=nh, len=hl, w=hw)
            hp = np.zeros((nh, 4), "<u2")
            hp[:, :3] = np.round(np.clip((h["p"] - lo) / sc, 0, 1) * 65535)
            hs = np.round(h["sw"] * 255).astype(int)
            hs[:, 0] += 255 - hs.sum(1)
            hb = (
                hp.tobytes()
                + np.c_[s7(h["d"]), np.round(h["l"] / hl * 127).astype("i1")].tobytes()
                + h["si"].astype("u1").tobytes()
                + hs.astype("u1").tobytes()
                + np.c_[q8(h["c"]), q8(h["w"] / hw)].tobytes()
                + np.c_[q8(h["g"]), np.zeros((nh, 3), "u1")].tobytes()
            )
        head = dict(
            name=s.name,
            verts=N,
            tris=len(s.t),
            lo=lo.round(5).tolist(),
            scale=float(sc),
            bones=[[b[0], b[1], b[2].round(4).tolist()] for b in s.bones],
            extras=s.extras,
            zones=s.zones,
            info=s.info,
        )

        def rnd(o):
            return (
                round(float(o), 4)
                if isinstance(o, (float, np.floating))
                else (
                    {k: rnd(v) for k, v in o.items()}
                    if isinstance(o, dict)
                    else (
                        [rnd(x) for x in o]
                        if isinstance(o, (list, tuple))
                        else rnd(o.tolist()) if isinstance(o, np.ndarray) else o
                    )
                )
            )

        j = json.dumps(rnd(head), separators=(",", ":")).encode()
        j += b" " * ((-len(j)) % 4)
        raw = (
            struct.pack("<4sI", b"CRT2", len(j))
            + j
            + pos.tobytes()
            + nr.tobytes()
            + cb.tobytes()
            + s.si.astype("u1").tobytes()
            + sw.astype("u1").tobytes()
            + np.c_[q8(s.col), q8(s.pat)].tobytes()
            + ext.tobytes()
            + hb
            + s.t.astype("<u2").tobytes()
        )
        open(path, "wb").write(base64.b64encode(raw))
        print(f"   {path}: {len(raw)*4//3//1024} KB, {len(s.bones)} bones, {nh} hairs")


# ---------- shared skeleton and body parts ----------
def spine(A, pel, sp, be, ch, n1, n2, hd, hp=None):
    A.bone("pelvis", "", (0, *pel))
    A.bone("spine", "pelvis", (0, *sp))
    A.bone("belly", "spine", (0, *be))
    A.bone("chest", "spine", (0, *ch))
    A.bone("neck1", "chest", (0, *n1))
    if n2:
        A.bone("neck2", "neck1", (0, *n2))
    A.bone("head", "neck2" if n2 else "neck1", (0, *hd))


def tail(A, T, R, k=0.045, tag="tail", par="pelvis", sq=(1, 1, 1), sig=0.03):
    n = len(T) - 1
    for i in range(n):
        A.bone(f"tail{i+1}", f"tail{i}" if i else par, T[i])
    A.group("tail", k)
    for i in range(n):
        A.rc("tail", f"tail{i+1}", T[i], T[i + 1], R[i], R[i + 1], 0.02, tag=tag, sq=sq, sig=sig)
    A.T = T


def paw(A, gr, bone, x, z, s=1.0, claws=0, wide=1.0, y0=0):
    A.el(
        gr, bone, (x, 0.042 * s + y0, z + 0.026 * s), (0.056 * s * wide, 0.042 * s, 0.068 * s), 0.025 * s, mirror=True, tag="paw"
    )
    for i, (dx, dz) in enumerate([(-0.036, 0.056), (-0.013, 0.076), (0.013, 0.076), (0.036, 0.056)]):
        dx *= wide
        A.el(
            gr,
            bone,
            (x + dx * s, 0.031 * s + y0, z + 0.017 * s + dz * s),
            (0.0185 * s * wide, 0.028 * s, 0.033 * s),
            0.010 * s,
            mirror=True,
            tag="paw",
        )
        if claws:
            for q in (1, -1):
                A.extra(
                    type="claw",
                    bone=bone if q > 0 else flip(bone),
                    path=[
                        (q * (x + dx * s), 0.030 * s + y0, z + (0.047 + dz) * s),
                        (q * (x + dx * s), 0.028 * s + y0, z + (0.047 + dz) * s + claws * 0.6),
                        (q * (x + dx * s), 0.010 * s + y0, z + (0.047 + dz) * s + claws),
                    ],
                    r0=0.0075 * s,
                    r1=0.001,
                )


def cloven(A, gr, bone, x, z, s=1.0):
    A.el(gr, bone, (x, 0.095 * s, z), (0.037 * s, 0.034 * s, 0.039 * s), 0.02, mirror=True)
    for dx in (-0.019 * s, 0.019 * s):
        A.rc(
            gr,
            bone,
            (x + dx * 0.5, 0.070 * s, z + 0.015 * s),
            (x + dx * 1.15, 0.021 * s, z + 0.036 * s),
            0.027 * s,
            0.026 * s,
            0.012,
            mirror=True,
            tag="hoof",
        )


def hoof(A, gr, bone, x, z, s=1.0):
    A.el(gr, bone, (x, 0.105 * s, z), (0.037 * s, 0.036 * s, 0.039 * s), 0.02, mirror=True)
    A.rc(
        gr,
        bone,
        (x, 0.075 * s, z + 0.012 * s),
        (x, 0.026 * s, z + 0.030 * s),
        0.036 * s,
        0.043 * s,
        0.015,
        mirror=True,
        tag="hoof",
        sq=(1, 0.62, 1.08),
    )


def pad(A, gr, bone, x, z, s=1.0, toes=(-42, 0, 42), nail="pad"):
    A.rc(
        gr,
        bone,
        (x, 0.055 * s, z),
        (x, 0.040 * s, z + 0.004),
        0.082 * s,
        0.086 * s,
        0.02,
        mirror=True,
        sq=(1, 0.55, 1.06),
        tag="foot",
    )
    A.group(gr[:1] + "nL", 0.006, mirror=True)
    for a in toes:
        r = np.radians(a)
        A.el(
            gr[:1] + "nL",
            bone,
            (x + np.sin(r) * 0.072 * s, 0.030 * s, z + np.cos(r) * 0.078 * s),
            (0.030 * s, 0.028 * s, 0.022 * s),
            0.004,
            rot=ry(a),
            mirror=True,
            tag="nail",
            sig=0.02,
        )


def front(A, S, E, W, F, r, foot, k=0.05, **f):
    """shoulder, elbow, wrist, foot joint; r: six radii"""
    for n, p, q in (("armL", S, "chest"), ("foreL", E, "armL"), ("cannL", W, "foreL"), ("ffootL", F, "cannL")):
        A.bone(n, q, p, True)
    A.group("fL", k, mirror=True)
    l = lambda *a: A.rc("fL", *a, mirror=True)
    V_ = np.array
    l("armL", S, E, r[0], r[1], 0.05)
    l("foreL", E, W, r[1] * 0.96, r[2], 0.05)
    A.el("fL", "cannL", W, (r[2] * 1.06, r[2] * 1.15, r[2] * 1.1), 0.03, mirror=True)
    l("cannL", W, F, r[3], r[4], 0.03)
    foot(A, "fL", "ffootL", F[0], F[2], **f)


def hind(A, HP, K, HK, F, r, foot, th=(0.09, 0.17, 0.16), k=0.055, **f):
    for n, p, q in (("thighL", HP, "pelvis"), ("shinL", K, "thighL"), ("hockL", HK, "shinL"), ("hfootL", F, "hockL")):
        A.bone(n, q, p, True)
    A.group("hL", k, mirror=True)
    l = lambda *a: A.rc("hL", *a, mirror=True)
    HP, K, HK = map(np.array, (HP, K, HK))
    m = HP * 0.62 + K * 0.38
    A.el("hL", "thighL", m, th, 0.06, mirror=True)
    l("thighL", HP * 0.35 + K * 0.65, K, r[0], r[1], 0.05)
    l("shinL", K, HK, r[1] * 0.92, r[2], 0.05)
    A.el("hL", "hockL", HK, (r[2] * 0.95, r[2] * 1.25, r[2] * 1.05), 0.03, mirror=True)
    l("hockL", HK, F, r[2] * 0.98, r[3], 0.03)
    foot(A, "hL", "hfootL", F[0], F[2], **f)


def legdirs(n):
    if n[:-1] in ("arm", "fore", "cann", "thigh", "shin", "hock"):
        return (0, -1, -0.4)
    if n[:-1] in ("ffoot", "hfoot"):
        return (0, -0.5, 0.8)


def std_dirs(A, tail=(0, -0.6, -0.8), ear=(0.1, -1, -0.1), bodyd=(0, -0.40, -1), neck=(0, -0.85, -0.55), legs=None):
    hz = -A.H.R[:, 2] if A.H else np.array([0, 0, -1.0])

    def d(n):
        if n.startswith("tail"):
            return tail
        if n in ("head", "jaw"):
            return hz
        if n.startswith("ear"):
            return (ear[0] if n[-1] == "L" else -ear[0], ear[1], ear[2])
        l = legdirs(n)
        if l:
            return l
        if n == "belly":
            return (0, -0.75, -1)
        if n.startswith("neck") or n == "chest":
            return neck
        return bodyd

    return d


def quadzones(A, nose=0.06, head=0.14, back=0.15, leg=0.08):
    Z = A.zone
    b = lambda n: A.bp(n)
    H = A.H
    Z("nose", "head", H.p(A.nosep), nose)
    Z("head", "head", H.o, head)
    if len(A.nosep) and np.linalg.norm(A.nosep) > head * 1.5:
        Z("head", "head", H.p(np.array(A.nosep) * 0.5), head * 0.7)
    names = [x[0] for x in A.bones]
    if "neck2" in names:
        Z("neck", "neck1", (b("neck1") + b("neck2")) / 2, back * 0.9)
        Z("neck", "neck2", (b("neck2") + b("head")) / 2, back * 0.75)
    else:
        Z("neck", "neck1", (b("neck1") + b("head")) / 2, back * 0.9)
    top = getattr(A, "topy", b("spine")[1] + 0.03)
    Z("back", "chest", (0, top, b("chest")[2]), back)
    Z("back", "spine", (0, top, b("spine")[2]), back)
    Z("back", "pelvis", (0, top, b("pelvis")[2]), back * 1.05)
    Z("belly", "belly", b("belly") - [0, 0.03, 0], back * 1.15)
    cf = b("chest") + [0, -0.12, 0.2]
    Z("chest", "chest", cf, back)
    if "armL" in names:
        for u, l, r in (("foreL", "cannL", 1.0), ("cannL", "ffootL", 0.85)):
            Z("leg", u, (b(u) + b(l)) / 2, leg * r, True)
        Z("leg", "ffootL", b("ffootL") + [0, -0.02, 0.03], leg, True)
    if "thighL" in names:
        for u, l, r in (("shinL", "hockL", 1.2), ("hockL", "hfootL", 0.85)):
            Z("hind", u, (b(u) + b(l)) / 2, leg * r, True)
        Z("hind", "hfootL", b("hfootL") + [0, -0.02, 0.03], leg, True)
    if hasattr(A, "T"):
        for i in range(len(A.T) - 1):
            Z("tail", f"tail{i+1}", (np.array(A.T[i]) + A.T[i + 1]) / 2, max(0.06, leg * 0.95))


def ear(A, o, rot, parts, tip=None, inner=None, k=0.03, H=None, sig=0.03):
    """parts: ellipsoids (bone,centre,radii,rot) in the ear's own frame"""
    H = H or A.H
    E = Frame(H.p(o), H.R @ rot)
    A.bone("earL", "head", H.p(o), True)
    if tip is not None:
        A.bone("earTipL", "earL", E.p(tip), True)
    A.group("eL", k, mirror=True)
    for p in parts:
        A.el("eL", p[0], p[1], p[2], 0.02, rot=p[3] if len(p) > 3 else np.eye(3), fr=E, mirror=True, tag="ear", sig=sig)
    if inner:
        A.group("eiL", 0.012, op=1, mirror=True)
        for p in inner:
            A.el("eiL", "earL", p[0], p[1], 0.01, rot=p[2] if len(p) > 2 else np.eye(3), fr=E, mirror=True)
    A.E = E
    return E


class HeadB:
    """builds a head in its own frame at any size"""

    def __init__(s, A, o, pitch, size=1.0, jp=(0, -0.06, 0.02), jo=18, shut=22, k=0.05, jk=0.018, bone="head"):
        s.A = A
        s.s = size
        A.H = Frame(o, rx(pitch))
        A.J = Frame(A.H.p(np.array(jp) * size), A.H.R @ rx(jo))
        s.H = A.H
        s.J = A.J
        A.hs = size
        A.bone("jaw", bone, A.J.o)
        s.bone = bone
        A.info.update(jawOpen=jo, jawShut=shut)
        A.group("skull", k)
        A.group("jaw", jk)
        A.group("nose", 0.010)
        s.m = lambda v: np.array(v, float) * size
        A.nosep = (0, 0, 0.2)

    def el(s, c, r, k=0.05, g="skull", **kw):
        s.A.el(g, kw.pop("bone", s.bone), s.m(c), s.m(r), k * s.s, fr=s.H, sig=kw.pop("sig", 0.013), **kw)

    def rc(s, a, b, ra, rb, k=0.045, g="skull", **kw):
        s.A.rc(g, kw.pop("bone", s.bone), s.m(a), s.m(b), ra * s.s, rb * s.s, k * s.s, fr=s.H, sig=kw.pop("sig", 0.013), **kw)

    def jel(s, c, r, k=0.025, **kw):
        s.A.el("jaw", "jaw", s.m(c), s.m(r), k * s.s, fr=s.J, sig=0.012, **kw)

    def jrc(s, a, b, ra, rb, k=0.03, both=True, **kw):
        for q in ((1, -1) if both else (1,)):
            s.A.rc("jaw", "jaw", s.m(a) * [q, 1, 1], s.m(b) * [q, 1, 1], ra * s.s, rb * s.s, k * s.s, fr=s.J, sig=0.012, **kw)

    def nose(s, c, r, k=0.01):
        s.A.el("nose", s.bone, s.m(c), s.m(r), k * s.s, fr=s.H, tag="nose", sig=0.01)
        s.A.nosep = s.m(c)

    def cheek(s, c, r):
        s.A.group("cheekfill", 0.03)
        s.A.el("cheekfill", s.bone, s.m(c), s.m(r), 0.02, fr=s.H, sig=0.03)

    def nostril(s, c, r, rot=np.eye(3)):
        s.A.group("nosL", 0.005, op=1, mirror=True)
        s.A.el("nosL", s.bone, s.m(c), s.m(r), 0.005, rot=rot, fr=s.H, mirror=True)
        s.nos = s.H.p(s.m(c))

    def eye(s, c, d, r):
        s.A.eye(s.H, s.m(c), d, r * s.s)

    def ear(s, o, rot, parts, tip=None, inner=None, k=0.03):
        q = s.s
        return ear(
            s.A,
            s.m(o),
            rot,
            [(p[0], s.m(p[1]), s.m(p[2]), *(p[3:])) for p in parts],
            None if tip is None else s.m(tip),
            None if inner is None else [(s.m(p[0]), s.m(p[1]), *(p[2:])) for p in inner],
            k * q,
        )

    def tongue(s, c, r):
        s.A.extra(type="tongue", bone="jaw", pos=s.J.p(s.m(c)), R=s.J.R, s=s.m(r).tolist())

    def mouth(s, c):
        s.A.extra(type="mouth", bone=s.bone, pos=s.H.p(s.m(c)))

    def tooth(s, pts, r0, r1=0.001, jaw=False, **kw):
        F = s.J if jaw else s.H
        for q in (1, -1):
            s.A.extra(
                type="tooth",
                bone="jaw" if jaw else s.bone,
                path=[F.p(s.m(p) * [q, 1, 1]).tolist() for p in pts],
                r0=r0 * s.s,
                r1=r1,
                **kw,
            )

    def whiskers(s, o, rows, ln, color="#fffaf0"):
        for q in (1, -1):
            for a, y, l in rows:
                a = np.radians(a)
                O = np.array([q * o[0], o[1] + y, o[2]])
                d = np.array([q * np.cos(a), np.sin(a), -0.16])
                s.A.extra(
                    type="whisker",
                    bone=s.bone,
                    color=color,
                    path=[
                        s.H.p(s.m(O + d * l * ln * t + np.array([0, -0.030 * t * t, -0.03 * t * t]))).tolist()
                        for t in (0, 0.35, 0.7, 1)
                    ],
                    r0=0.0016,
                    r1=0.0004,
                )


def headmasks(A):
    """head coordinates in the head's own units"""
    A.h = A.Hl / A.hs
    A.j = A.Jl / A.hs
    A.isH = A.grpin("skull", "cheekfill", "nose")
    A.isJ = A.grpin("jaw")
    A.isE = A.grpin("eL", "eR")
    A.hd = A.isH | A.isJ
    A.inner = (
        A.isE & (np.einsum("ij,ij->i", A.n, np.where(A.v[:, :1] > 0, 1, -1) * (MXR(A))) > 0.25)
        if hasattr(A, "E")
        else np.zeros(A.N, bool)
    )


def MXR(A):
    z = A.E.R[:, 2]
    zl = np.tile(z, (A.N, 1))
    zr = np.tile(MX @ z, (A.N, 1))
    return np.where(A.v[:, :1] > 0, zl, -zr)


def finish_face(A, mouth="#9a4a4c", rim="#1d1513", rimw=1.28, nose=None, furface=0.45):
    m = A.mouthmask()
    A.mm = m
    r = A.eyeR
    rd = ss(r * rimw * 1.10, r * rimw * 0.97, A.eyeD)
    A.paint(rd, rim, 0.95)
    if nose:
        A.paint(A.grpin("nose"), nose)
        A.gloss = np.maximum(A.gloss, A.grpin("nose") * 0.9)
    A.paint(ss(0.25, 0.7, m), mouth)
    A.gloss = np.maximum(A.gloss, m * 0.8)
    A.pat = A.pat * (1 - np.clip(rd + ss(0.2, 0.6, m) + A.grpin("nose") * (nose is not None), 0, 1))
    A.fur = (
        A.fur
        * (1 - ss(r * rimw * 1.55, r * rimw * 1.02, A.eyeD))
        * (1 - ss(0.1, 0.5, m))
        * (1 - A.grpin("nose") * (nose is not None))
    )


def poisson(P, r, seed=1, mask=None):
    rg = np.random.default_rng(seed)
    o = rg.permutation(len(P))
    out = []
    cell = {}
    r = np.broadcast_to(r, len(P))
    for i in o:
        if mask is not None and not mask[i]:
            continue
        k = tuple(np.floor(P[i] / 0.12).astype(int))
        ok = True
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                for c in (-1, 0, 1):
                    for j in cell.get((k[0] + a, k[1] + b, k[2] + c), ()):
                        if np.linalg.norm(P[i] - P[j]) < r[i]:
                            ok = False
        if ok:
            cell.setdefault(k, []).append(i)
            out.append(i)
    return np.array(out)

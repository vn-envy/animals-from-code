"""Dumps what the launch film draws: every animal's primitives, and for the tiger the steps in between.

python3 film/stages.py      writes film/data/*.json (not kept in the repo)
"""

import base64, ctypes, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "sculpt"))
from build import ANIMALS
from sculpt import L, marching_cubes

OUT = os.path.join(HERE, "data")
b64 = lambda a: base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()


def grid(A, lo, n, h):
    vp, out = ctypes.c_void_p, np.empty(n, np.float32)
    L.grid(
        A.P.ctypes.data_as(vp),
        len(A.P),
        A.G.ctypes.data_as(vp),
        len(A.G),
        lo.ctypes.data_as(vp),
        ctypes.c_double(h),
        *map(int, n),
        out.ctypes.data_as(vp)
    )
    return marching_cubes(out, 0.0)


def prims(A):
    names = {}
    return [
        dict(
            t=int(p["type"]),
            op=int(A.G[p["group"]]["op"] or m["op"]),
            g=names.setdefault(m["group"], len(names)),
            c=p["c"].round(4).tolist(),
            M=p["M"].round(5).tolist(),
            b=p["b"].round(5).tolist(),
            r=[round(float(p["r0"]), 4), round(float(p["r1"]), 4)],
            rad=p["rad"].round(4).tolist(),
        )
        for p, m in zip(A.P, A.meta)
    ]


os.makedirs(OUT, exist_ok=True)
facts = {}
for name in sys.argv[1:] or ANIMALS:
    A, _ = ANIMALS[name]()
    d = dict(prims=prims(A), groups=list(dict.fromkeys(m["group"] for m in A.meta)))
    facts[name] = dict(
        shapes=len(A.P), carve=sum(p["op"] == 1 for p in d["prims"]), bones=len(A.bones), points=len(A.v), tris=len(A.t)
    )
    if name == "tiger":
        h, lo = 0.014, A.v.min(0) - 0.05
        n = np.ceil((A.v.max(0) + 0.05 - lo) / h).astype(int) + 1
        kp, kg, d["blend"] = A.P["k"].copy(), A.G["k"].copy(), []
        for s in np.linspace(0.02, 1, 36) ** 1.2:
            A.P["k"], A.G["k"] = kp * s, kg * s
            v, t, _, _ = grid(A, lo, n, h)
            v = v * h + lo
            add = [i for i, p in enumerate(d["prims"]) if p["op"] == 0]
            grp = np.array([d["prims"][i]["g"] for i in add])[A.D(v)[:, add].argmin(1)]
            d["blend"].append(
                dict(v=b64(v.astype("<f4")), n=b64(A.grad(v).astype("<f4")), g=b64(grp.astype("u1")), t=b64(t.astype("<u4")))
            )
        A.P["k"], A.G["k"] = kp, kg
        h, lo = 0.0068, A.v.min(0) - 0.05
        facts[name]["raw"] = len(grid(A, lo, np.ceil((A.v.max(0) + 0.05 - lo) / h).astype(int) + 1, h)[1])
    json.dump(d, open(os.path.join(OUT, name + ".json"), "w"))
old = os.path.join(OUT, "facts.json")
if os.path.exists(old):
    facts = {**json.load(open(old)), **facts}
json.dump(facts, open(old, "w"))
print(json.dumps(facts))

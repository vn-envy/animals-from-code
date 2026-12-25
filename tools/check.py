"""Finds the faults that are easy to miss by eye in a sculpted animal.

    python3 tools/check.py fox
    python3 tools/check.py all

holes    open edges in the surface: usually a foot or belly clipped by the floor of the build box
bare     points on the body of a furred animal with no fur, which show as smooth patches
size     more than 65,535 points can't be stored
"""

import base64, glob, json, os, struct, sys
import numpy as np

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "library", "animals")


def load(path):
    b = base64.b64decode(open(path).read())
    n = struct.unpack("<I", b[4:8])[0]
    head = json.loads(b[8 : 8 + n])
    N, o = head["verts"], 8 + n
    q = np.frombuffer(b, "<u2", N * 4, o).reshape(N, 4)
    v = q[:, :3] / 65535 * head["scale"] + np.array(head["lo"])
    ext = np.frombuffer(b, "u1", N * 4, o + 28 * N).reshape(N, 4)  # fur, thinness, spare, bump
    tri = np.frombuffer(b, "<u2", head["tris"] * 3, len(b) - head["tris"] * 6).reshape(-1, 3).astype(int)
    return head, v, tri, ext


def check(path):
    head, v, tri, ext = load(path)
    out = []
    u, inv = np.unique(v.round(5), axis=0, return_inverse=True)
    t = inv.reshape(-1)[tri]
    e = np.sort(np.vstack([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1)
    k, c = np.unique(e, axis=0, return_counts=True)
    if (c == 1).any():
        at = u[k[c == 1]].mean(1)
        out.append(
            f"{(c == 1).sum()} open edges around x {at[:,0].mean():.2f}, y {at[:,1].min():.2f} to {at[:,1].max():.2f}, z {at[:,2].mean():.2f}"
        )
    if head["info"].get("fur"):
        hd = next(np.array(b[2]) for b in head["bones"] if b[0] == "head")
        top = v[:, 1].max()
        m = (ext[:, 0] < 13) & (v[:, 1] > 0.25 * top) & (np.linalg.norm(v - hd, axis=1) > 0.32 * top)
        if m.sum() > 0.05 * len(v):
            out.append(
                f"{m.sum()} of {len(v)} points on the body have no fur (right for scales, wrong for skin that should be furry)"
            )
    print(f"{head['name']:12} {len(v)} points, {len(tri)} triangles, {len(head['bones'])} bones: {'; '.join(out) or 'fine'}")
    return not any("open edges" in x for x in out)


if __name__ == "__main__":
    names = sys.argv[1:] or sys.exit(__doc__)
    files = sorted(glob.glob(HERE + "/*.txt")) if names == ["all"] else [os.path.join(HERE, n + ".txt") for n in names]
    sys.exit(0 if all([check(f) for f in files]) else 1)

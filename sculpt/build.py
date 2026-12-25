"""Builds animals from their scripts.

python3 sculpt/build.py fox                 one animal, into library/animals/
python3 sculpt/build.py fox tiger --out somewhere/
python3 sculpt/build.py examples/wolf.py    every animal in a script of your own
python3 sculpt/build.py all
python3 sculpt/build.py --list
"""

import argparse, importlib.util, os, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cat, cats, cow, dog, elephant, hoofed, rare, sea

ANIMALS = {}
for m in (cow, dog, cat, elephant, hoofed, cats, rare, sea):
    ANIMALS.update(m.ANIMALS)


def from_file(path):
    """a script of your own: it needs a dict called ANIMALS, like the ones in this folder"""
    spec = importlib.util.spec_from_file_location(os.path.basename(path)[:-3], path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    ANIMALS.update(m.ANIMALS)
    return list(m.ANIMALS)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("names", nargs="*")
    p.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "library", "animals"))
    p.add_argument("--list", action="store_true")
    a = p.parse_args()
    if a.list or not a.names:
        print(" ".join(ANIMALS))
        return
    names = list(ANIMALS) if a.names == ["all"] else [k for n in a.names for k in (from_file(n) if n.endswith(".py") else [n])]
    bad = [n for n in names if n not in ANIMALS]
    if bad:
        sys.exit(f"Unknown: {', '.join(bad)}. Known: {' '.join(ANIMALS)}")
    os.makedirs(a.out, exist_ok=True)
    for n in names:
        t = time.time()
        A, comb = ANIMALS[n]()
        A.write(comb, os.path.join(a.out, n + ".txt"))
        print(f"   {time.time()-t:.0f} s")


if __name__ == "__main__":
    main()

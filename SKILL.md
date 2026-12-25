---
name: animals-from-code
description: Use, change or make realistic 3D animals built entirely in code. Use when someone wants an animal in a web page, game, app or 3D scene (31 are ready, as three.js characters that move and react, and as GLB files), or wants a new animal sculpted, painted, furred, rigged, animated and voiced without a modelling program.
license: MIT
---

# Animals from code

Thirty-one lifelike animals. Every shape, coat, movement, background and sound comes from the scripts in this folder. No scans, stock models, image files or recordings went in, and everything is MIT licensed.

| Folder | What is in it |
|---|---|
| `library/` | The animals as they run in a browser, and a full page that shows them. `library/js/animal.js` is the short way to put one in any three.js scene |
| `glb/` | The same 31 as standard `.glb` files: painted mesh, skeleton, three clips |
| `sculpt/` | The Python that makes the animals, backgrounds and sounds |
| `tools/` | A viewer, contact sheets, fault checks, the GLB export |
| `examples/` | The smallest working page |

Names: cow, horse, sheep, pig, rabbit, dog, cat, elephant, lion, tiger, giraffe, zebra, panda, fox, redpanda, snowleopard, pangolin, okapi, rhino, gharial, shoebill, axolotl, dolphin, orca, humpback, whaleshark, turtle, octopus, manta, clownfish, penguin. Details and signature moves: [references/animals.md](references/animals.md).

## Pick the route

**They want one of these animals in something they are making.**
- A web page or three.js scene: `library/js/animal.js`. Fur, eyes and live movement all work. Read [references/use.md](references/use.md).
- Blender, Unity, Godot, Unreal, or any other viewer: a file from `glb/`. The coat is painted there, because fur is a shader and glTF can't carry it. Say so before they find out.
- A whole page of animals to touch and feed: copy `library/` and edit `library/js/animals.js`. Read [references/page.md](references/page.md).

**They want an animal that isn't here, or a different version of one that is.** Read [references/sculpt.md](references/sculpt.md). Start from the nearest existing animal, never from nothing.

**They want a new move, reaction, place or sound.** Read [references/move.md](references/move.md) or [references/places-and-sounds.md](references/places-and-sounds.md).

## Set up

Using the animals needs nothing but a web server, because browsers won't load modules from `file://`:

```
python3 -m http.server          # then open /examples/one-animal.html or /library/
```

Making or changing them needs Python 3.10 or newer, a C compiler (used once, for `sculpt/field.c`) and:

```
pip install -r requirements.txt
playwright install chromium     # for the pictures and the GLB export
```

If `library/animals/` is empty, this is the small version of the skill: run `python3 sculpt/build.py all` first (about a minute), and `python3 tools/export_glb.py all` if GLB files are wanted.

## The loop for making one

```
python3 sculpt/build.py fox         # 1 to 4 seconds
python3 tools/check.py fox          # holes, bare patches
python3 tools/preview.py fox        # eight views in preview/fox.jpg: open it and look
python3 tools/preview.py fox --move trick
```

Look at the picture after every change. Numbers that seem right often look wrong, and the fault is nearly always proportion before it is detail. Put a mental picture of the real animal beside it and ask, in this order: is the silhouette right from the side, is the head the right size, are the legs the right length and thickness, do the eyes sit where they should. Paint and fur come after all four are yes.

## Rules that save time

- One unit is about the height of a cow's back. Up is Y, the animal faces +Z, its left side is +X. Name left-side bones and groups with `L`; the right side is made by `mirror=True`.
- Feet stand at y = 0 and nothing goes below it. The build box in `A.build(lo, hi)` must be larger than the animal on every side, with `lo[1]` a little under zero, or the surface gets cut open. `tools/check.py` finds this.
- The jaw is sculpted open, so that the inside of the mouth exists. The movement code closes it.
- A build is repeatable: the same script gives the same file, byte for byte. So a changed file means a changed animal.
- Keep to what is true about the animal: number of toes, how the ears sit, where the stripes break. That is what makes it look real, more than any amount of extra detail.
- Fur hides small mistakes and exaggerates thick limbs. Sculpt a furry animal slimmer than it should look.

## When you hand it over

Say which files are theirs to take and that the licence is MIT: keep the notice, do what they like. three.js, bundled in `library/js/lib/`, has its own MIT notice. If they are putting facts about an animal in front of children, tell them that the sentences in `animals.js` were written from general knowledge and haven't been checked by a zoologist.

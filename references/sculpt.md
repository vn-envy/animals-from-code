# Making an animal

An animal is a Python function that lists shapes, says which bone each belongs to, then paints the result. `examples/wolf.py` is a complete one, made from the fox in `sculpt/cats.py`. Read the two side by side before starting.

## 1. Start from the nearest one

| It is like | Start from | In |
|---|---|---|
| a cat of any size | `cat`, or `bigcat()` | `cat.py`, `cats.py` |
| a dog, wolf, jackal | `fox`, `dog`, or `examples/wolf.py` | `cats.py`, `dog.py` |
| a deer, antelope, horse, donkey, camel | `equid()` | `hoofed.py` |
| a goat, sheep, pig, cow, buffalo | `sheep`, `pig`, `cow` | `hoofed.py`, `cow.py` |
| a bear, badger, raccoon | `panda`, `redpanda` | `rare.py` |
| a rhino, hippo, elephant | `rhino`, `elephant` | `rare.py`, `elephant.py` |
| a rabbit, hare, squirrel, mouse | `rabbit` | `rare.py` |
| a lizard, crocodile, newt | `gharial`, `axolotl` | `rare.py` |
| something with scales or plates | `pangolin` | `rare.py` |
| a whale, dolphin, seal | `dolphin`, `orca`, `humpback` | `sea.py` |
| a fish, shark or ray | `clownfish`, `whaleshark`, `manta` | `sea.py` |
| a bird that stands | `penguin`, `shoebill` | `sea.py` |

Copy the function into a file of your own, end it the way `examples/wolf.py` ends (a dict called `ANIMALS`), and build it:

```
python3 sculpt/build.py mine.py
python3 tools/check.py mine
python3 tools/preview.py mine --like fox      # moves like a fox until you give it its own
```

Build it once before changing anything, so you know the copy works.

## 2. Shape

Units: a cow's back is about 1. Y is up, the animal faces +Z, its left is +X.

```python
A = Beast("wolf", grain=430, rough=0.8, iris="#c9a24a", pupil="round")
spine(A, pelvis, spine, belly, chest, neck1, neck2, head)     # (height, z) of each joint
A.group("body", 0.05)                                          # shapes in a group melt together
A.el("body", "chest", (0, .755, .18), (.138, .205, .215), 0.09)        # ellipsoid: group, bone, centre, radii, blend
A.rc("body", "chest", (0, .82, .25), (0, .98, .46), .140, .112, 0.09, bone2="neck1")   # rounded cone from a to b
front(A, shoulder, elbow, wrist, foot, radii, paw)            # a pair of legs, with their bones
hind(A, hip, knee, hock, foot, radii, paw)
tail(A, points, radii)
B = HeadB(A, (0, 1.115, .610), 9, 1.12)                        # head: where, nose-down angle, size
B.el(...); B.rc(...); B.nose(...); B.jrc(...); B.ear(...); B.eye(...); B.tongue(...); B.whiskers(...)
A.build(lo, hi, 0.0066, 26000, zoom=[(z0, z1, 1.7)])           # box, grid step, triangles, where to keep more detail
```

- The blend radius decides how things join. 0.09 to 0.11 for torso shapes, 0.05 for a limb, 0.02 for toes and lips. Too large and it looks inflated, too small and it looks like balloons tied together.
- `op=1` on a group carves instead of adding: nostrils, ear hollows, eye sockets.
- `mirror=True` makes the other side. Give it the left (+X) one, with a bone and group ending in `L`.
- `foot` is one of `paw`, `hoof`, `cloven`, `pad`.
- Skin weights come from the shapes: a point follows the bones of the shapes nearest to it. If something moves with the wrong bone, the shape beside it has the wrong bone.
- `sig` (default 0.03) is how softly weights spread. Small for faces (0.013) so that the jaw doesn't drag the cheek.
- "dropped a loose piece" when building means a shape touches nothing. Move it closer or raise its blend.
- More triangles isn't more likeness. 26,000 is plenty with fur; bare skin with folds wants 34,000 to 46,000.

Get the outline right first, from the side and the front, before the face. Then the face. Then stop.

## 3. Paint

After `build`, everything is an array with one value per point: `A.v` positions, `A.h` positions in the head's own frame, `A.hd` true on the head, `A.isJ` jaw, `A.isE` ears, `A.inner` the ear's hollow, `A.on("tail")` anything tagged.

```python
A.base("#8d857a")
A.paint(mask, "#3a3632", 0.85)          # mask is 0 to 1 per point
```

Build masks from `ss(a, b, x)` (a soft step from a to b), `blob(v, centre, radii)` and `noise(v, frequency, seed, octaves)`. Always add a little noise to the edge of a marking. Real coats have no clean lines.

- Mark by where it is on the body, not by height alone. In the first version of the wolf the dark back was `height > 0.8`, and the raised neck came out as a black collar. Adding distance from the spine fixed it.
- Stripes and spots go in `A.pat` (0 to 1) with the second colour in `Beast(second=...)`. The shader sharpens that edge per hair, so they stay crisp close up. Tiger: a sine along the body, bent by noise. Leopard and giraffe: distances to scattered points (`poisson`).
- Colours in sunlight come out lighter than the hex you typed. Go a step darker and less saturated than a photo.

## 4. Fur, skin, hair

```python
A.fur = np.full(A.N, 0.52)              # length per point, as a share of A.info["fur"]
A.setfur(mask, 0.12)                    # short on the legs, nearly none on the muzzle
A.info["fur"] = 0.068                   # the longest hair, in units
finish_face(A, nose="#15100f", mouth="#8a3f46")
```

- `finished()` returns the animal and `flow(A, std_dirs(A, tail=..., ear=...))`: which way the hair lies on each part. Wrong directions look wrong at once, mostly on ears and tails.
- Manes, tail tufts and beards are `A.strands(mask, count, length, direction, colour)`.
- Bare hide: leave `fur` at 0, set `A.bump` for wrinkles and `A.gloss` for wet parts, and `Beast(hide=...)` for creases (see `rhino` and `elephant`).
- Scales are real relief: a `disp=` function given to `build` (see `pangolin`, `gharial`, `turtle`).

## 5. Look, then fix the biggest thing

Open `preview/<name>.jpg` after every build. If two attempts at the same fault haven't fixed it, compare the numbers with a neighbour that looks right instead of nudging again.

| What you see | Usually |
|---|---|
| A hole under the feet or belly | the build box is too tight: lower `lo[1]` to -0.012 |
| A toy | head too big, legs too thick, eyes too large |
| Staring | eyes too far forward, or white showing: lower `irisSize`, darken `white` |
| A mask-like face | no brow or cheek shapes between the eyes and muzzle |
| Plastic | no noise in the paint, or `spec` too high |
| Hedgehog | fur too long for the size, or combed straight out |
| Bald ring round the eyes | `rimw` too large in `finish_face` |

## 6. Make it a member

Borrowing with `like` is enough for most uses. To give it its own place, voice and moves on the page, add a line for it in each of these, copying the animal it came from:

1. `library/js/motion.js`, table `B`: size, resting angle, walking speed and gait, how the ears and tail are carried, its signature move (`trick`), small habits (`idles`). Animals that sit also need a line in `SIT`.
2. `library/js/world.js`, `HOME`: where it lives.
3. `library/js/animals.js`: `T` (name, group, snack, sentences), `CALLS` (how many), `TRICK_SOUND`, `TOUCH`.
4. `sculpt/voices.py`: a function named after it that writes `name1`, `name2`. See [places-and-sounds.md](places-and-sounds.md).
5. `python3 tools/faces.py name`: its round picture for the picker.

Then open `/library/`, choose it, touch every part, feed it and press the star.

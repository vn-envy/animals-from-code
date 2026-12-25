# Animals from code

![All 31 animals, lined up on yellow](media/all.jpg)

Thirty-one lifelike 3D animals, written as Python and JavaScript. Bodies, coats, eyes, movement, backgrounds and voices all come out of the scripts in this folder. No modelling program, scans, stock assets, image files or recordings.

MIT. Use them in games, films, products, classrooms. Keep the licence notice in copies of the source, and that's all.

**[Watch the 85-second film](media/launch.mp4)**: how each one is made, then what it does when you touch it.

![A tiger being built: shapes, one blended body, mesh, bones, paint, fur, eyes, movement](media/build.webp)

## Take what you need

| You want | Take |
|---|---|
| An animal in a web page that moves, looks at you and reacts to touch | [`library/js/animal.js`](references/use.md): three lines of code |
| A model for Blender, Unity, Godot or Unreal | a file from [`glb/`](glb): painted mesh, skeleton, three clips |
| The whole page, with places, sounds, feeding and touch | the [`library/`](references/page.md) folder, on any static host |
| A new animal | [`sculpt/`](references/sculpt.md). [`examples/wolf.py`](examples/wolf.py) is a wolf made from the fox |
| Claude to do any of this for you | this repo, as a skill |

## Try it

```
git clone https://github.com/vn-envy/animals-from-code
cd animals-from-code
python3 -m http.server
```

Then open `http://localhost:8000/library/`, or `/examples/one-animal.html?octopus`.

```js
import { addAnimal } from './library/js/animal.js';

const fox = await addAnimal(scene, 'fox');
fox.update(dt, camera);     // every frame
fox.trick();                // dives nose first after a mouse
fox.touch(raycaster);       // an ear, the back, the tail: each has its own answer
```

## As a skill for Claude

The repo is a skill: `SKILL.md` is at the top. In Claude Code, for all your projects:

```
git clone https://github.com/vn-envy/animals-from-code ~/.claude/skills/animals-from-code
```

Then ask for things like "put an axolotl on my 404 page", "make me a red deer", or "teach the panda to wave".

To upload it somewhere with a size limit, such as claude.ai, leave out the parts that scripts can make again:

```
zip -r animals-from-code.zip . -x '.git/*' 'glb/*' 'media/*' 'film/*' 'library/animals/*'
```

## How an animal is made

1. **Shapes.** A script places 25 to 347 ellipsoids and rounded cones, each tied to a bone.
2. **Blend.** A distance field melts them into one surface (`sculpt/field.c`).
3. **Mesh.** Marching cubes, then cut from about 200,000 triangles to about 26,000.
4. **Bones.** Each point follows the bones of the shapes it grew from.
5. **Paint.** Masks, noise and formulas, one colour per point. A tiger's stripes are a bent sine wave.
6. **Fur.** The skin drawn again 14 times, each a little further out, with a shader cutting hairs from it. Manes are separate strands.
7. **Movement.** No recorded clips. Feet plant themselves, springs carry the rest.
8. **Place and voice.** Backdrops painted in NumPy, calls from a model of a throat.

One animal takes a few seconds, all 31 about a minute, and the same script always gives the same file.

```
pip install -r requirements.txt
playwright install chromium         # only for pictures and GLB export
python3 sculpt/build.py fox
python3 tools/preview.py fox
```

The 31 are listed in [references/animals.md](references/animals.md).

The film is made the same way. `film/stages.py`, `film/render.py`, `film/music.py` and `film/join.py`, in that order, draw it frame by frame, write its music and put it together. That takes about an hour and a half on two processor cores.

## What to know before you rely on it

- **Fur is a shader.** It runs in three.js. The GLB files have a painted coat and the right outline, but no hairs.
- **GLB files** pass the Khronos validator and open in three.js. Nobody has tried them in Blender or a game engine yet.
- **Speed.** The page was tuned for phones, but tested in a desktop browser at phone size, not on a range of phones.
- **Voices** were matched to real calls by their spectrum, not by ear.
- **The facts** in the page were written from general knowledge. Have someone check them before children learn from them.

Fixes for any of these are welcome.

## Licence

[MIT](LICENSE), for the code and for everything it makes. three.js is bundled under its own MIT licence: see [THIRD_PARTY.md](THIRD_PARTY.md).

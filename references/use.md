# Using an animal

## In a web page

The least that works is `examples/one-animal.html`: a scene, a light, one animal, a tap. The parts that matter:

```html
<script type="importmap">{ "imports": { "three": "./library/js/lib/three.module.min.js" } }</script>
<script type="module">
  import * as THREE from 'three';
  import { addAnimal } from './library/js/animal.js';

  const fox = await addAnimal(scene, 'fox', { x: 0, z: 0, facing: 20 });
  // every frame, with the seconds since the last one
  fox.update(dt, camera);
</script>
```

Files needed: `library/js/` and, for each animal used, `library/animals/<name>.txt` (0.5 to 1.4 MB). Sounds are in `library/snd/`. They have to be served, not opened from disk.

three.js 0.186.1 is bundled. Another recent version should work, but the fur changes three's own shader text, so test it before promising it.

### addAnimal(scene, name, options)

| Option | Default | |
|---|---|---|
| `x`, `z` | 0 | where it stands |
| `facing` | its resting angle | degrees; 0 looks along +Z |
| `arrive` | false | walks or swims in instead of being there |
| `shells` | 14 | layers of fur: 8 for a small or distant animal, 20 for a close-up |
| `water` | false | light and haze of the sea, for sea animals under water |
| `sound` | none | `new Sound()` from `library/js/sound.js`; call `sound.wake()` from a tap |
| `like` | none | for an animal of your own: whose movement to borrow |
| `base` | `library/animals/` | where the files are, if you moved them |

It returns:

| | |
|---|---|
| `update(dt, camera)` | moves it. It looks at the camera |
| `trick()` | the move it is known for |
| `act(name)` | any move; `acts` lists them |
| `call()` | its voice, with the mouth moving to it |
| `touch(raycaster)` | reacts to a tap, returns `{ zone, at }`, or null if the ray missed |
| `hit(raycaster)` | the same without reacting |
| `pet(true, zone)` | being stroked, until `pet(false)` |
| `look(vector)` | looks at a point; `look(null)` goes back to the camera |
| `sit(true)` | for those that sit: dog, cat, fox and panda |
| `remove()` | takes it out and frees its memory |
| `object`, `actor` | the three.js group, and the full movement object |

### Light

The scene needs at least one `DirectionalLight`: hair shine and light through ears come from its direction. A `HemisphereLight` at about 1.5 fills the shade. The animals were tuned for `ACESFilmicToneMapping`. Under flat light, fur looks like felt.

### Speed

Fur is the cost: each layer draws the whole animal again. On a phone, one animal at 14 layers is what the page here uses, and it drops layers if frames come slowly. For a herd, use 6 to 8 layers and turn off `castShadow` on the distant ones. For dozens at once, use the GLB files instead, which have no fur layers.

## In Blender, Unity, Godot, Unreal

Take a file from `glb/`. Each has:

- the body with vertex colours, a skeleton (11 to 69 bones), and separate eyes, lids, claws, whiskers, teeth and hair on it
- three clips: `idle` (8 s, loops), `walk` or `swim` (loops, on the spot), `signature` (once)
- facing +Z, feet at the origin, about one unit tall. Scale it to the animal's real size

Two things to tell people:

- The colour is vertex colour. Blender shows it once the material's Base Color takes a Color Attribute node (its importer normally adds this). In Unity, use a glTF importer such as glTFast, which reads vertex colours.
- The fur isn't there. The surface is pushed out to about half the coat, so the outline is right, and the coat is painted on. For real fur, use the web version or add hair in the program, with the colours as they are.

All 31 pass the Khronos glTF validator with no errors. They have been opened in three.js. They have not been opened in Blender, Unity, Godot or Unreal yet.

`python3 tools/export_glb.py fox` makes them again after a change.

# The page

`library/` is a finished page: pick an animal, watch it arrive, touch it, stroke it, drag its snack to its mouth, press the star for its signature move. It was made for a phone held upright and also fits a desktop window. It has no build step and calls nothing outside itself except one font from Google Fonts. Delete that `<link>` in `index.html` to stop even that.

Put the folder on any static host and it runs. It loads one animal and one place at a time (1 to 2 MB) and lets go of old ones, because phones run out of memory.

| File | |
|---|---|
| `js/animals.js` | names, sentences, snacks, sounds, reactions. Most changes start and end here |
| `js/main.js` | camera, touch, feeding, picking |
| `js/world.js` | places: light, ground, plants, water |
| `js/food.js` | the snacks |
| `js/motion.js`, `acts.js`, `swim.js` | movement |
| `js/creature.js` | loads the files, and draws skin, fur, hair and eyes |
| `js/sound.js` | plays clips, and lets a mouth follow them |
| `faces/` | round pictures for the picker: `python3 tools/faces.py name` |

**Fewer animals:** delete their entries from `T` in `animals.js`. The picker, the counts and the shelves follow. Then delete their files.

**Another language:** every sentence is in `animals.js`, and a handful of labels are in `index.html` and `main.js`.

**The facts** were written from general knowledge and haven't been checked by a zoologist. Check the ones you keep if children will learn from them.

`window.__manual`, if set before the page loads, gets the page's inner parts and stops its clock. The launch film and tests use it to step through time.

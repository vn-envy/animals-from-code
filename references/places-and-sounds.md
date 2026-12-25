# Places and sounds

## Backdrops and grounds

`sculpt/places.py` paints 14 backdrops and 11 tiling grounds with NumPy and OpenCV: `python3 sculpt/places.py savanna g_mud`, or no names for all 25 (about 20 seconds). Same script, same picture, byte for byte.

Backdrops are 19:13 with the horizon at 59% of the height. The page puts a ground plane in front, fading into the picture at the horizon, so the lowest third should be plain and close to the ground's colour.

To add one, write a function with `@place` that returns a float image (`H` x `W` x 3, 0 to 1), using the helpers at the top: `sky`, `glow`, `ridge`, `peaks`, `field`, the `Leaves` brush, `lens` for blur, `rays`. Blur everything behind the animal: a sharp backdrop makes it look pasted on. Then name it in `PLACES` in `library/js/world.js` with its light, and point an animal at it in `HOME`. A place with a `g` gets that ground; one with `water` gets light ripples and distance haze.

A ground is a function with `@ground` that returns a square image which tiles. `tf()` makes noise that wraps round.

The grass, rocks, ferns, corals, fish and falling leaves are built in `world.js`, and the snacks in `food.js`. No files there.

## Voices

`sculpt/voices.py` writes 72 short sounds with a voice model: harmonics of a pitch, shaped by the resonances of a throat, with wobble, roughness and breath added. No recordings.

```python
@snd
def fox():
    F = [(900, 320, 1), (1900, 480, 0.9), (3200, 800, 0.45)]        # resonances: frequency, width, strength
    y = voice(0.17,                                                  # seconds
        [[0, 520], [0.3, 900], [1, 480]],                            # pitch over time (0 to 1)
        F,
        [[0, 0], [0.12, 1], [0.5, 0.7], [1, 0]],                     # loudness over time
        breath=0.5, rough=0.35, rrate=60, jit=0.03, tilt=0.6,
        scale=[[0, 0.8], [0.35, 1.1], [1, 0.75]])                    # the mouth opening and closing
    out("fox1", room(y, 0.45, 0.22, 8), h=260)
```

- Pitch and resonances come from the size of the animal: a cow sits near 175 Hz with its first resonance near 500, a cat near 650 with 980.
- `rough` with `rrate` is the grit of a growl, `breath` is air, `sub` adds the octave below that big throats have.
- `scale` moves all the resonances together. It is what turns a tone into a "moo" or a "meow", so give it the most care.
- `room` adds a little of the space around.

Each voice has its own random stream, so building one gives the same result as building all. Needs `ffmpeg`.

The cow, dog, cat, sheep and pig were matched to the pitch and spectrum of real calls. They were tuned by looking at spectrograms, not by ear, so listen before you rely on one.

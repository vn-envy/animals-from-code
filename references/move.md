# Movement

Nothing is a recorded clip. Each frame, `library/js/motion.js` (land animals and birds) or `library/js/swim.js` (sea animals) works out a pose from scratch, in layers:

1. breathing and shifting weight
2. walking: each foot has a planted spot in the world and stays there until its turn to step, and the leg is solved from hip to foot
3. small habits (`idles`), at random intervals
4. being stroked, talking, eating
5. acts: named moves, any number at once
6. springs, so the head, ears, tail and trunk arrive late and settle

A layer never sets a bone directly. It adds to a set of channels, called `c`, and the last step turns those into bones. That is why two moves can overlap without fighting.

## Adding a move

In `library/js/acts.js` (or `SWIMACTS` in `swim.js`):

```js
tilt: {
  dur: 1.6,                                  // seconds
  f: (u, t, c, k, side) => {                 // u: 0 to 1 through the move, t: seconds
    const e = hump(u, 0.25, 0.3);            // rises over the first 25%, falls over the last 30%
    c.hr += side * 16 * e;                   // head roll, degrees
    c.earF += 8 * e;                         // ears forward
  },
},
```

Start from zero and end at zero, or it will snap. `hump` and `bump` do that for you. Add `stand: 1` if a sitting animal has to get up first.

| Channel | | Channel | |
|---|---|---|---|
| `px py pz` | body position | `hp hy hr` | head pitch, yaw, roll |
| `bp by br` | whole body | `np ny nr` | neck |
| `sp sy sr` | back half | `jaw tongue tongueLong` | mouth |
| `cp cy cr` | chest | `earF earO eL eR` | ears forward, out, left, right |
| `jump` | off the ground, feet and all | `tp ty tc tw` | tail up, sideways, curl, wag |
| `raise.fL` and so on | lifts one foot | `lid pupil` | eyes |
| `wing wingF` | birds | `trL trC trS trP` | trunk |
| `tint` | mud, or an octopus changing colour | `ball` | rolling up |

For swimmers: `fwd fz py` travel, `yaw pitch roll` turning, `wag beat` how hard and fast the tail works, `fin finL finR`, `arm armI` one octopus arm.

Watch it with `python3 tools/preview.py fox --move tilt --seconds 1.6`, then live in `tools/view.html?fox`. Weight is what gives a move away: the body should drop before it rises, and something should arrive late.

## How one animal carries itself

Table `B` in `motion.js`. The useful ones: `scale`, `yaw` (resting angle), `speed`, `period` (seconds per stride), `gait` (which foot goes when: `WALK`, `AMBLE`, `TROT`, `HOP`), `duty` (share of the stride a foot is down), `lift`, `heavy`, `ear`, `tail`, `sit`, `trick`, `idles`. Heavier animals have a longer `period`, a higher `duty` and a lower `lift`.

## Reactions

`TOUCH` in `library/js/animals.js` says what a tap on each part does: `[move, call number or sound name]`, taken in turn. The parts themselves (`nose head ear neck chest belly back leg hind tail fin`) are spheres on bones, set by `quadzones()` in the sculpting script.

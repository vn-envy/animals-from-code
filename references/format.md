# The file format

`library/animals/<name>.txt` is base64 of one binary block, so that any host will serve it. Everything is little-endian. `write()` in `sculpt/kit.py` makes it and `parse()` in `library/js/creature.js` reads it.

| Part | Size | |
|---|---|---|
| `CRT2` | 4 | |
| length of the header | 4 | uint32 |
| header | n | JSON, padded with spaces to a multiple of 4 |
| position + shade | 8 per point | uint16 x 4: x, y, z as 0 to 65535 of `scale`, added to `lo`; ambient shade |
| normal + creases | 4 | int8 x 4 |
| hair direction + wetness | 4 | int8 x 4 |
| bones | 4 | uint8 x 4 |
| weights | 4 | uint8 x 4, adding to 255 |
| colour + pattern | 4 | uint8 x 4, colour to the power 1/2.2 |
| fur length, thinness, spare, spare | 4 | uint8 x 4 |
| hair strands, if `info.hair` | 28 each | root, direction and length, bones, weights, colour and width, droop |
| triangles | 6 each | uint16 x 3 |

The header holds `name`, `verts`, `tris`, `lo`, `scale`, `bones` (name, parent, position), `extras` (eyes, horns, claws, teeth, whiskers, tongue, collar), `zones` (where a touch lands) and `info` (fur length, how far the jaw was sculpted open, and `look`: the colours and settings of the shaders).

`tools/check.py` has a short reader in Python.

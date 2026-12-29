# The inside of the ship

Everything you see when you turn away from the door: cabin, cockpit and the crew's things. The same model sits in the ship you fly and in the one the opening film flies through.

    pip install bpy scipy opencv-python-headless fonttools brotli

| Script | Does | Takes |
| --- | --- | --- |
| `tiles.py ../../tex` | the eight surfaces: paint, quilt, floor, canvas, crackle, metal, wood, card | 15 s |
| `decals.py ../../tex/cb_decal.webp` | labels, instrument faces, and the photographs, taken by `photos.py`. Also writes `decals.json`, which says where each one is | 30 s |
| `build.py` | the model itself, read by the next two | 5 s |
| `look.py OUT.png YAW PITCH` | a quick picture from the gunner's eye, without the game | 20 s |
| `bake.py [2048] [96]` | bounced light and worn edges, then packs it all. `1024 12` is a fast draft | several minutes |

Space is in metres with the nose at +x, up at +y and the gunner facing -z. `kit.py` has the shapes to build with.

- Put new things inside `with group('cab')`. `shell` is only drawn in the ship you fly. A group whose name starts with `swing_` hangs from the point named in `PIVOT` and sways as the ship moves. `day_0` to `day_7` are the crosses on the calendar, one more for every sortie flown.
- The film's ship has a slimmer nose. `bake.py` finds what would stick out through it and puts that in a group called `nose`, which the film leaves out.
- The bake stores how much of each kind of light reaches a spot, not the light itself: near door sky, far door sky, ground, and sun bounced off the floor and walls. The game multiplies those by the hour and the weather, so one bake serves every sortie.
- After any change here run `node tools/check.js --fix`.

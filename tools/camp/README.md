# The camps

Houses, stores, watchtowers, bunkers, fences and everything lying about between them.

    pip install bpy numpy scipy pillow opencv-python-headless

| Script | Does | Takes |
| --- | --- | --- |
| `tiles.py ../../tex` | the thirteen surfaces: thatch, fringe, mat, mud, bamboo, wood, cloth, palm, earth, plain, stucco, tile, tin | 15 s |
| `build.py` | the models, read by the next one | |
| `pack.py [rays] [names]` | how much sky reaches each corner, which piece each corner belongs to, then packs `models/camp.bin`. `pack.py 32` is a fast draft | 10 s |

Space is in metres, up at +y. The game draws it all 1.36 times larger, as it does the people. `kit.py` has the shapes to build with.

- Every pole, bag, wall slab and strip of thatch is its own piece, numbered in the file. That is what lets a building come apart. `stay=True` is for earth, which stays where it is. A shape made from several parts that must fly as one goes in a function marked `@one`.
- `fine=True` is detail phones leave out. `loose=True` is anything with ragged edges, which casts no shadow.
- `@model(name, ground=-.45)` says where the ground is when the shade is worked out, for a shape that sinks into the soil or stands high on something else. `whole=True` is a thing that never breaks up, such as the heavy gun or a boat's hull.
- A sheet built from `gridF` must have its faces outward. Inside out it draws, but it is lit from below and comes out nearly black.
- Where each thing stands, how many rounds it takes, what burns and what it is worth is in `js/camp.js`: `PLAN` and `KIND`.
- A `PLAN` has `list` (what stands where), `yards` and `paths` (bare trodden ground), `runs` (fences, which leave a gap where a path goes through), `trees` and `ash` (burnt ground round a ruin). The trees and grass of the valley keep clear of all of it by themselves.
- `hp` in `KIND` is rounds on target. One round counts once for each building it goes through, however fast the game is running.
- The town is one more `PLAN`, with `r` for how far out it reaches. `layTown` in `js/land.js` levels the ground and clears the paddies under it, and `tools/ui/map.py` reads its houses for the briefing map, so draw the map again if they move.
- Shop signs are real Vietnamese trades, written as strokes: the last words given to `shop_one` and `shop_two`. Accents follow their letter, as in `PHO+?`. A new letter goes in `STROKES`.
- After any change here run `node tools/check.js --fix`.

## What it is based on

US Army film in the National Archives, looked at as stills on archive.org: 111-LC-46108 and 46109 (a new village near Tuy Hoa in 1962: shaggy thatch beside neat, leaning fences of sharpened bamboo), "Strategic Hamlet Draper" (rows of houses, frayed eaves, mud walls), "Vietnam Village Reborn" (cracked mud over woven lath, a ragged gable), a film of resettled families in Quang Ngai (wide flat drying baskets) and 111-LC-51381, 49912 and 51206.

# Land bakers

The limestone towers, their rock, and the two earth layers of the ground.

| Script | Makes | Time |
| --- | --- | --- |
| `karst.py` | `models/karst.bin`: three towers carved in 3D, each once in full and once light for phones and the river's mirror | about 5 minutes |
| `rock.py` | `tex/gr_rock_c.webp`, `tex/gr_rock_n.webp`: 150 m of limestone cliff that wraps round | 1 minute |
| `earth.py` | `tex/gr_mud_*.webp`, `tex/gr_dirt_*.webp`: mud and trodden red earth, 7 m and 6.5 m | 1 minute |
| `tile.py` | nothing. The noise and light the other two share | |

Needs Python with numpy, scipy and Pillow, and for `karst.py` also scikit-image and `bpy`.

    cd tools/land
    SIZE=1024 python3 rock.py /tmp/out --look /tmp/rock.png      a quick look, lit, laid twice over so a seam would show
    python3 rock.py ../../tex                                    the real thing
    python3 earth.py ../../tex --look /tmp/earth.png
    python3 karst.py /tmp/k.bin --draft --only k5                one tower, coarse
    python3 karst.py ../../models/karst.bin
    cd ../.. && node tools/check.js --fix

## How the game uses them

- `js/world.js` (`karstHook`) lays the rock on from two sides at 150 m and again at 40 m, bends the light with it, and lets plants grow where its blue channel says there is a ledge or a crack. Phones get the light towers and the large scale only.
- Each corner of a tower also carries three numbers: how open it is to the sky, how green, and how pale the rock is there.
- `js/land.js` moves the blue of every `gr_*_n` (shade between blades and clods) into the colour's alpha when the game loads. It decides which layer wins where two meet, and darkens the hollows close to the ship.
- `earth.py` holds the average colour of mud and earth to what the rest of the ground was tuned for. Change `WANT` and the look of the whole valley moves.

## What has no baker

These were made before this folder existed and the scripts that made them are lost. They can be used as they are, but not baked again:

- `tex/land_h.webp`, `tex/land_f.webp`, `tex/land_o.webp`: the shape of the valley, its plots and paths, and the hills
- `tex/gr_grass_*`, `tex/gr_litter_*`, `tex/gr_rice_*`: the other three ground layers
- `tex/wave_n.webp`: the ripples on the river

# Crew models

Builds `models/crew.json` and `tex/crew_*.webp`: the seated Huey gunner, his flight gear and his baked textures.

Order: `cloth.py` (drapes the fatigues), `gear.py` (helmet, visor, vest, boots), `high.py` (seams, creases, skin), then `bk.sh 2048` (low-poly versions, bakes, packing).

Needs Python with `bpy`, numpy, scipy, pillow and scikit-image, a copy of the MakeHuman assets in `mh/` (the base body is CC0), and `scene.json`, a dump of the game's Huey, gun and glove geometry.

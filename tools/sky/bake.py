"""python3 bake.py <sky binary> <tex dir> [moods...]    renders the domes and packs them into tex/sky_*.webp

The packed picture holds sqrt(light / 6); js/world.js squares it again. Brightness is set per mood so the air matches the sunlight levels in G.moods.
"""
import subprocess, sys, os, numpy as np
from PIL import Image
exe, tex, *only = sys.argv[1:]; W, H = 6144, 1536; tmp = os.path.dirname(os.path.abspath(exe))
# overall brightness and tint per mood
GAIN = dict(dusk=(13.8, 13.3, 12.8), haze=(8.3, 8.3, 7.7), monsoon=(.50, .49, .47), night=(9.6, 9.7, 8.5), dawn=(33., 27., 27.))
# bright cloud over deep blue shows its squares when the picture is packed too hard
QUALITY = dict(haze=95)
for m in only or GAIN:
    f = f'{tmp}/{m}.f32'; subprocess.run([exe, m, f, str(W), str(H), '2'], check=True); a = np.fromfile(f, np.float32).reshape(H // 2, 2, W // 2, 2, 3).mean((1, 3)) * np.array(GAIN[m], np.float32) # kept at 3072 x 768: the clouds hold no detail beyond that, and full size is 48 MB on the graphics card
    # half a level of noise keeps the smooth blue from banding
    x = np.sqrt(np.clip(a, 0, 6) / 6) * 255; rng = np.random.default_rng(1); x += (rng.random(x.shape[:2]) + rng.random(x.shape[:2]) - 1)[..., None] * .8
    Image.fromarray(np.clip(x + .5, 0, 255).astype(np.uint8)).save(f'{tex}/sky_{m}.webp', quality=QUALITY.get(m, 90), method=6, use_sharp_yuv=True); print(m, a.mean((0, 1)), os.path.getsize(f'{tex}/sky_{m}.webp'))

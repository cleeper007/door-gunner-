"""python3 see.py OUT.png W H MOOD a.f32 [b.f32 ...]     shows camera views from ./sky, one under the other, near enough as the game will

  gcc -O3 -march=native -ffast-math -fopenmp sky.c -o /tmp/sky -lm
  /tmp/sky haze /tmp/a.f32 1000 420 1 250 16 60 && python3 see.py /tmp/a.png 1000 420 haze /tmp/a.f32     five seconds
"""
import os, re, sys, numpy as np
from PIL import Image
out, W, H, mood, *files = sys.argv[1:]; W, H = int(W), int(H)
G = eval(re.search(r'GAIN = (dict\(.*?\)\))', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bake.py')).read()).group(1))  # the same brightness bake.py uses
def tone(a): return (a * (2.51 * a + .03)) / (a * (2.43 * a + .59) + .14)
Image.fromarray(np.concatenate([(np.clip(tone(np.fromfile(f, np.float32).reshape(H, W, 3) * np.array(G[mood]) * .85), 0, 1) ** (1 / 2.2) * 255).astype(np.uint8) for f in files])).save(out)

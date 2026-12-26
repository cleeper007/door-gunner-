"""look at a bake the way the game lights it: python3 view.py in.npz out.png [frames...]"""
import os, sys, numpy as np, cv2
d = np.load(sys.argv[1]); fs = [int(a) for a in sys.argv[3:]] or list(range(0, 64, 4)); C = []
for f in fs:
    h, g, a = [d[k][f].astype(np.float32) for k in ('heat', 'light', 'alpha')]; h = h[..., None]; g = g[..., None]; a = a[..., None]
    e = np.array([1., .20, .02]) * h + np.array([1., .62, .22]) * .22 * h * h / (1 + .12 * h * h)
    sm = np.array([float(q) for q in os.environ.get('SM', '.030,.028,.027').split(',')]) * (.55 + 4.2 * g); bg = np.array([.35, .42, .48]); c = bg * (1 - a) + sm * a + e; c = c * 1.1; c = np.clip(c * (2.51 * c + .03) / (c * (2.43 * c + .59) + .14), 0, 1) ** .4545; C.append(c)
n = int(np.ceil(np.sqrt(len(C) * 1.5))); C += [np.zeros_like(C[0])] * (-len(C) % n); cv2.imwrite(sys.argv[2], (np.vstack([np.hstack(C[i:i + n]) for i in range(0, len(C), n)])[..., ::-1] * 255).astype(np.uint8))

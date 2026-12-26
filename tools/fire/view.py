"""look at a bake the way the game lights it: [ASP=2] python3 view.py in.npz out.png [frames...]"""
import os, sys, numpy as np, cv2
d = np.load(sys.argv[1]); fs = [int(a) for a in sys.argv[3:]] or list(range(0, 64, 4)); C = []; asp = float(os.environ.get('ASP', 1)); NT = float(os.environ.get('NIGHT', 0))
for f in fs:
    h, g, a = [d[k][f].astype(np.float32) for k in ('heat', 'light', 'alpha')]; h = np.minimum(h, 3.)[..., None]; g = g[..., None]; a = a[..., None]; A = 1 - (1 - a) * np.exp(-h * .9)
    q = h ** 1.4 * 2.1; e = (np.array([1., .165, .012]) * q + np.array([1., .55, .13]) * .17 * q * q / (1 + .09 * q * q)) * (1 - .55 * NT)
    x = np.clip(h / .3, 0, 1); sm = np.array([.027, .025, .023]) * (1 - .88 * x * x * (3 - 2 * x)) * (.6 + 4.5 * g); bg = np.array([.10, .13, .07]) * (1 - .93 * NT); c = bg * (1 - A) + sm * A * (1 - .9 * NT) + e
    c = np.clip(c * (2.51 * c + .03) / (c * (2.43 * c + .59) + .14), 0, 1) ** .4545; C.append(cv2.resize(c, None, fx=max(asp, 1) * 1.5, fy=1.5, interpolation=cv2.INTER_CUBIC) if asp != 1 else c)
W = int(os.environ.get('COLS', 0)) or int(np.ceil(np.sqrt(len(C) * 1.5 / asp))); C += [np.zeros_like(C[0])] * (-len(C) % W); cv2.imwrite(sys.argv[2], (np.clip(np.vstack([np.hstack(C[i:i + W]) for i in range(0, len(C), W)]), 0, 1)[..., ::-1] * 255).astype(np.uint8))

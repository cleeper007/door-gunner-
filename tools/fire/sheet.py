"""python3 sheet.py <tex dir> <models dir> boom=a.npz napalm=b.npz flame=c.npz burst=d.npz
One grey picture per effect, 2048 x 5120: heat, coverage, then light (half size) beside the two motion maps (quarter size).
Colour channels in a WebP share their detail, which smears fire into smoke, so nothing here is packed as colour."""
import sys, os, json, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom
tex, mod = sys.argv[1:3]; TIME = dict(boom=(3.9, 1.55), napalm=(4.8, 1.4), burst=(2.9, 1.6), flame=(3.6, 1.)); mf = mod + '/fx.json'; meta = json.load(open(mf)) if os.path.exists(mf) else {}  # keep the effects not being rebuilt
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def grid(a, c): return np.vstack([np.hstack([a[r * 8 + k] for k in range(8)]) for r in range(8)]) if a.shape[1] == c else grid(a.reshape(64, c, a.shape[1] // c, c, a.shape[1] // c).mean((2, 4)), c)
for arg in sys.argv[3:]:
    name, f = arg.split('='); d = np.load(f); h, l, a, mx, my = [d[k].astype(np.float32) for k in ('heat', 'light', 'alpha', 'mx', 'my')]; n = h.shape[1]
    if n < 256: h, l, a, mx, my = [np.stack([zoom(q, 256 / n, order=1) for q in v]) for v in (h, l, a, mx, my)]; n = 256
    y = 1 - (np.arange(n) + .5) / n; x = (np.arange(n) + .5) / n; e = ss(0, .05, x) * ss(0, .05, 1 - x); up = ss(1., .86, y) if name == 'flame' else ss(1., .93, y); w = (up[:, None] * e[None]).astype(np.float32); h *= w; a *= w
    L, ex = TIME[name]; T = L * (np.arange(65) / 63) ** ex if name != 'flame' else L * np.arange(65) / 64; dt = np.diff(T)[:, None, None]
    for i in range(64):
        k = a[i] + .3 * np.minimum(h[i], 1) + 1e-4
        for v in (l, mx, my): b = gaussian_filter(v[i] * k, 6) / gaussian_filter(k, 6); q = np.clip(k * 6, 0, 1); v[i] = v[i] * q + b * (1 - q)
    mv = [gaussian_filter(np.clip(q * dt, -.08, .08), (0, 1.5, 1.5)) / .16 + .5 for q in (mx, my)]; o = np.zeros((5120, 2048), np.float32)
    o[:2048] = grid(np.sqrt(np.clip(h / 3, 0, 1)), 256); o[2048:4096] = grid(a, 256); o[4096:, :1024] = grid(np.sqrt(np.clip(l, 0, 1)), 128); o[4096:4608, 1024:1536] = grid(mv[0], 64); o[4608:, 1024:1536] = grid(mv[1], 64)
    Image.fromarray(np.clip(o * 255 + .5, 0, 255).astype(np.uint8)).save(f'{tex}/{name}.webp', quality=82, method=6); c = d['crops'][:, 2]; meta[name] = [round(float(q / c.max()), 4) for q in c]
json.dump(meta, open(mf, 'w'))

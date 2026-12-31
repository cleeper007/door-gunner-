# The thirteen surfaces the camps are built from, as one tall strip each for colour and relief: tex/camp_c.webp, tex/camp_n.webp
#   python3 tiles.py ../../tex        about 15 seconds
# Relief keeps the slope in red and green. Blue is how much is there: ragged straw and palm leaf have gaps, the rest is solid.
# Every tile repeats, except that the hanging ones (fringe, palm) only repeat sideways: their top is the tied end and their bottom the loose ends.
import sys, numpy as np, cv2; from PIL import Image
from scipy.ndimage import gaussian_filter, distance_transform_edt as edt
NAMES = ['thatch', 'fringe', 'mat', 'mud', 'bamboo', 'wood', 'cloth', 'palm', 'earth', 'plain', 'stucco', 'tile', 'tin']
S, OUT = 1024, 512; R = np.random.default_rng(1968); Y, X = np.mgrid[0:S, 0:S] / S
def noise(fx, fy, p=1.0, seed=0):       # smooth noise that repeats, about fx by fy lumps across the tile, from 0 to 1
    r = np.random.default_rng(seed + 77).normal(size=(S, S)); kx = np.fft.fftfreq(S) * S / fx; ky = np.fft.fftfreq(S) * S / fy; k = np.hypot(*np.meshgrid(kx, ky)); f = np.exp(-(k ** 2) / 2) + .35 * np.exp(-((k / 2.6) ** 2) / 2) * p + .15 * np.exp(-((k / 6) ** 2) / 2) * p; a = np.fft.ifft2(np.fft.fft2(r) * f).real; a -= a.mean(); return np.clip(.5 + a / (a.std() * 4.4), 0, 1)
mix = lambda a, b, t: np.asarray(a, float) * (1 - np.asarray(t)[..., None]) + np.asarray(b, float) * np.asarray(t)[..., None]
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def slope(h, k, wrapy=True):
    dx = np.roll(h, -1, 1) - np.roll(h, 1, 1); dy = np.roll(h, -1, 0) - np.roll(h, 1, 0)
    if not wrapy: dy[0] = dy[-1] = 0
    n = np.dstack([-dx * k, -dy * k, np.ones_like(h)]); return n / np.linalg.norm(n, axis=2, keepdims=True)
def strands(n, pal, wid, length, y0, lean, wrapy, base, curl=.02, tip=.0):      # painted one over the other, darkest and deepest first
    col = np.zeros((S, S, 3), np.float32); h = np.zeros((S, S), np.float32); a = np.zeros((S, S), np.float32); col[:] = base; pal = np.array(pal)
    for i in range(n):
        d = i / n; w = R.uniform(*wid); L = length() * S; x, y = R.uniform(0, S), y0() * S; c = pal[R.integers(len(pal))] * R.uniform(.72, 1.18) * (.42 + .62 * d); ln = R.normal(0, lean); q = R.normal(0, curl); t = np.linspace(0, 1, 7); P = np.c_[x + (ln * t + q * t * t) * L, y + t * L]
        for ox in (-S, 0, S):
            for oy in ((-S, 0, S) if wrapy else (0,)):
                p = P + (ox, oy)
                if p[:, 0].max() < -8 or p[:, 0].min() > S + 8 or p[:, 1].max() < -8 or p[:, 1].min() > S + 8: continue
                for j in range(6):
                    ww = max(1, int(round(w * (1 - tip * (j + 1) / 6)))); A, B = [tuple(int(v * 16) for v in p[k]) for k in (j, j + 1)]
                    cv2.line(col, A, B, tuple((c * .62).tolist()), ww + 1, cv2.LINE_AA, 4); cv2.line(col, A, B, tuple(c.tolist()), ww, cv2.LINE_AA, 4); cv2.line(h, A, B, d + .02, ww + 1, cv2.LINE_AA, 4); cv2.line(h, A, B, d + .12, max(1, ww // 2), cv2.LINE_AA, 4); cv2.line(a, A, B, 1., ww + 1, cv2.LINE_AA, 4)
    return col, h, a
STRAW = [(.60, .49, .30), (.52, .43, .28), (.66, .55, .35), (.45, .38, .27), (.57, .50, .38), (.38, .31, .21), (.70, .60, .40)]
def thatch():
    c, h, a = strands(5200, STRAW, (2, 5), lambda: R.uniform(.18, .6), lambda: R.uniform(0, 1), .10, True, (.20, .16, .10)); return c * (.80 + .4 * noise(5, 3, seed=1))[..., None], slope(h, 2.6), None
def level(c, a, mean):      # the same brightness from the tied end down, so a course does not draw a dark line under itself; only the last tips go darker
    w = a + 1e-3; row = gaussian_filter((c.mean(2) * w).sum(1) / w.sum(1), 24, mode='nearest'); return c * ((1 - .30 * sm(.84, 1., Y[:, 0])) * np.mean(mean) / row)[:, None, None]
def fringe():
    dens = noise(9, 1, seed=2)[0]; c, h, a = strands(3000, STRAW, (2, 5), lambda: min(1.08, R.uniform(.42, .74) + abs(R.normal(0, .13))), lambda: -.08, .05, False, (.30, .24, .15), .05, .5)
    a = np.clip(a, 0, 1); a[:int(S * .30)] = 1; return level(c, a, (.49, .415, .28)), slope(h, 2.6, False), a
def mat():      # split bamboo woven over two, under two
    n = 28; q = S / n; col = np.zeros((S, S, 3)); h = np.zeros((S, S)); xi, yi = (X * n).astype(int), (Y * n).astype(int); u, v = X * n - xi, Y * n - yi; over = ((xi + yi) % 4) < 2; tx = R.uniform(.74, 1.14, n); ty = R.uniform(.68, 1.08, n); wx = R.uniform(-.022, .022, (n, 3)); wy = R.uniform(-.022, .022, (n, 3))
    gx, gy = noise(170, 6, seed=3), noise(6, 170, seed=4); rx = 1 - (2 * u - 1) ** 2; ry = 1 - (2 * v - 1) ** 2; base = np.array((.58, .49, .33)); cx = (base + wx[xi] * .5) * (tx[xi] * (.66 + .62 * gx))[..., None]; cy = (base * (.92, .94, .98) + wy[yi] * .5) * (ty[yi] * (.66 + .62 * gy))[..., None]
    ph = ((xi + yi) % 2 + np.where(over, v, u)) / 2; arch = np.sin(np.pi * ph); hx = rx ** .45 * .55 + arch * .55; hy = ry ** .45 * .55 + arch * .55; col = np.where(over[..., None], cx, cy); h = np.where(over, hx, hy); edge = np.where(over, rx, ry); col *= (.30 + .70 * sm(.02, .40, edge))[..., None] * (.62 + .46 * arch)[..., None] * (.82 + .36 * noise(3, 3, seed=5))[..., None]; return col, slope(gaussian_filter(h, 1.2, mode='wrap'), 5), None
def cells(n, seed):      # distance to the nearest crack
    r = np.random.default_rng(seed); p = (np.stack(np.meshgrid(np.arange(n), np.arange(n)), -1).reshape(-1, 2) + r.uniform(.08, .92, (n * n, 2))) / n; wx, wy = X + .018 * (noise(9, 9, seed=seed) - .5) * 4, Y + .018 * (noise(9, 9, seed=seed + 1) - .5) * 4; f1 = np.full((S, S), 9.); f2 = f1.copy()
    for a, b in p: dx = np.abs(wx - a) % 1; dy = np.abs(wy - b) % 1; d = np.hypot(np.minimum(dx, 1 - dx), np.minimum(dy, 1 - dy)); m = d < f1; f2 = np.where(m, f1, np.minimum(f2, d)); f1 = np.where(m, d, f1)
    return f2 - f1
def mud():
    big, fine = noise(4, 4, seed=10), noise(60, 60, seed=11); e = cells(9, 12); gate = sm(.40, .62, noise(4, 4, seed=13)); crack = (1 - sm(.0012, .0060, e)) * gate; e2 = cells(23, 15); crack2 = (1 - sm(.0008, .0034, e2)) * sm(.52, .72, noise(5, 5, seed=16)) * .7; k = np.maximum(crack, crack2)
    c = mix((.52, .42, .30), (.70, .60, .46), sm(.25, .75, big)); c *= (.80 + .38 * fine)[..., None]; c = mix(c, (.60, .37, .22), sm(.60, .85, noise(3, 7, seed=17)) * .55); h = big * 1.2 + fine * .22 + noise(18, 18, seed=18) * .6
    fl = np.zeros((S, S), np.float32)
    for _ in range(420):
        x, y, a, L = R.uniform(0, S), R.uniform(0, S), R.uniform(0, 7), R.uniform(8, 30)
        for ox in (-S, 0, S):
            for oy in (-S, 0, S): cv2.line(fl, (int(x + ox), int(y + oy)), (int(x + ox + np.cos(a) * L), int(y + oy + np.sin(a) * L)), 1., 1, cv2.LINE_AA)
    c = mix(c, (.76, .66, .44), fl * .6); c = mix(c, (.16, .11, .07), k * .85); return c, slope(h + fl * .10 - k * .7, 3), None
def bamboo():
    at = np.array([.06, .37, .66, .93]); d = np.abs(Y[..., None] - at); d = np.minimum(d, 1 - d).min(-1); g = noise(90, 2, seed=20); node = np.exp(-(d / .0065) ** 2); ring = np.exp(-((d - .017) / .008) ** 2); c = mix((.50, .45, .33), (.68, .62, .46), sm(.2, .8, g)); c = mix(c, (.50, .49, .34), sm(.45, .8, noise(3, 2, seed=21)) * .5); c *= (.86 + .3 * noise(14, 9, seed=22))[..., None]; c = mix(c, (.27, .22, .13), node * .85); c = mix(c, (.80, .75, .58), ring * .45); c = mix(c, (.30, .27, .21), sm(.55, .95, noise(14, 5, seed=23)) * .45); return c, slope(node * 1.8 + ring * .5 + g * .16, 3), None
def wood():
    g = noise(80, 3, seed=30) * .6 + noise(26, 2, seed=31) * .4; cr = (1 - sm(.29, .37, noise(50, 2, seed=32))); c = mix((.30, .245, .18), (.53, .45, .345), sm(.25, .75, g)); c = mix(c, (.10, .075, .05), cr * .8); c *= (.82 + .36 * noise(3, 3, seed=33))[..., None]; return c, slope(g * 1.4 - cr * 1.2, 3), None
def cloth():
    n = 128; u, v = X * n * np.pi, Y * n * np.pi; w = np.abs(np.sin(u)) * (np.sin(u + v) > 0) + np.abs(np.sin(v)) * (np.sin(u + v) <= 0); c = mix((.50, .455, .345), (.66, .61, .48), w * .7 + .3 * noise(80, 80, seed=40)); c = mix(c, (.40, .29, .19), sm(.35, .95, noise(4, 4, seed=41)) * .5); return c, slope(gaussian_filter(w, 1, mode='wrap') * .5 + noise(5, 4, seed=42) * 3, 2.2), None
def palm():      # nipa: long folded leaflets doubled over a lath, some split, some curled
    P = [(.56, .49, .37), (.47, .40, .29), (.62, .54, .40), (.40, .34, .25), (.53, .43, .29)]; c, h, a = strands(420, P, (20, 44), lambda: R.uniform(.55, .90) + abs(R.normal(0, .08)), lambda: -.05, .045, False, (.26, .21, .15), .06, .75); a = np.clip(a, 0, 1); a[:int(S * .32)] = 1; g = noise(200, 3, seed=50); c = level(c * (.62 + .74 * g)[..., None], a, (.47, .40, .29)); return c, slope(gaussian_filter(h, 1.5) * 1.5 + g * .30, 2.2, False), a
def earth():
    a, b, f = noise(5, 5, seed=60), noise(22, 22, seed=61), noise(90, 90, seed=62); c = mix((.36, .215, .125), (.56, .37, .235), sm(.25, .75, b * .6 + f * .4)); c *= (.76 + .45 * a)[..., None]; return c, slope(a * 2 + b * 2.6 + f * .7, 3), None
def plain():
    f, a = noise(120, 120, seed=70), noise(5, 5, seed=71); return np.repeat((.66 + .16 * f + .20 * (a - .5))[..., None], 3, 2), slope(f * .22 + a, 2), None
# ---------- the town ----------
def stucco():      # limewash over plaster: old coats showing through, hairline cracks, and here and there a scab that has come off down to the brick
    big, mid, fine = noise(3, 3, seed=80), noise(14, 14, seed=81), noise(110, 110, seed=82); e = cells(6, 83); k = (1 - sm(.0008, .0036, e)) * sm(.50, .70, noise(4, 4, seed=84)); c = mix((.70, .68, .63), (.86, .845, .80), sm(.3, .7, big)); c *= (.90 + .10 * mid + .12 * (fine - .5))[..., None]
    c = mix(c, (.60, .57, .50), sm(.56, .80, noise(7, 7, seed=85)) * .45); b = sm(.955, .975, noise(4, 4, seed=86) * .86 + mid * .14); row = np.floor(Y * 26); bx = (X * 11 + (row % 2) * .5) % 1; by = (Y * 26) % 1; j = np.minimum(sm(0, .06, bx) * sm(0, .06, 1 - bx), sm(0, .14, by) * sm(0, .14, 1 - by)); br = mix((.52, .47, .40), (.50, .34, .26), j) * (.75 + .5 * fine)[..., None]; c = mix(c, br, b); c = mix(c, (.34, .31, .27), k * .7); return c, slope(mid * .5 + fine * .10 - k * .5 - b * 1.1 + b * j * .5, 3), None
def tile():      # clay roof tiles in courses, down the tile is down the roof
    nx, ny = 12, 14; row = np.floor(Y * ny).astype(int); u = X * nx + (row % 2) * .5; col_ = np.floor(u).astype(int) % nx; u = u % 1; v = Y * ny % 1; r = np.random.default_rng(90); t = r.uniform(.70, 1.18, (ny, nx)); g = r.uniform(0, 1, (ny, nx)); c = mix((.44, .245, .165), (.55, .34, .235), g[row, col_]) * t[row, col_][..., None]; c = mix(c, (.25, .22, .18), sm(.45, .85, noise(5, 5, seed=91)) * .60); c = mix(c, (.33, .36, .22), sm(.62, .85, noise(11, 11, seed=92)) * .45); c *= (.82 + .34 * noise(90, 90, seed=93))[..., None]
    gap = sm(0, .07, u) * sm(0, .07, 1 - u); lip = sm(0, .16, v); c *= (.35 + .65 * gap)[..., None] * (.42 + .58 * lip)[..., None]; h = np.sin(np.pi * u) ** .6 * .7 + v * 1.0; return c, slope(gaussian_filter(h, 1.6, mode='wrap'), 5), None
def tin():      # corrugated iron, the ribs running down the roof, rusting from the laps and the nail holes
    n = 16; w = np.sin(X * n * 2 * np.pi); lap = np.minimum(np.abs(Y - .5), np.minimum(Y, 1 - Y)); ru = sm(.42, .74, noise(9, 3, seed=95) * .62 + noise(40, 9, seed=96) * .25 + .22 * np.exp(-lap / .05)); c = mix((.50, .515, .52), (.66, .67, .665), noise(4, 8, seed=97)); c = mix(c, mix((.30, .15, .08), (.50, .27, .14), noise(60, 30, seed=98)), ru * .88); c *= (.78 + .24 * (w * .5 + .5))[..., None]; c *= (.55 + .45 * sm(.0, .008, np.abs(Y - .5)))[..., None]; return c, slope(w * 2.6 + noise(60, 60, seed=99) * .2, 3), None
def make(n):
    global R; R = np.random.default_rng(1968 + NAMES.index(n)); return globals()[n]()
if __name__ == '__main__':
    from multiprocessing import Pool
    out = sys.argv[1] if len(sys.argv) > 1 else '../../tex'; C, N = [], []
    with Pool(4) as pool: done = pool.map(make, NAMES)
    for n, (c, nm, a) in zip(NAMES, done):
        a = np.ones((S, S)) if a is None else a
        if a.min() < 1: i = edt(a < .5, return_distances=False, return_indices=True); c = np.where((a < .5)[..., None], c[i[0], i[1]], c)      # colour carries on into the gaps so the edges never show a rim
        C.append(cv2.resize(np.clip(c, 0, 1).astype(np.float32), (OUT, OUT), interpolation=cv2.INTER_AREA)); N.append(cv2.resize(np.dstack([nm[..., 0] * .5 + .5, nm[..., 1] * .5 + .5, a]).astype(np.float32), (OUT, OUT), interpolation=cv2.INTER_AREA)); print(n, np.round(C[-1].mean((0, 1)), 3), 'filled', round(float(a.mean()), 3))
    for k, a, q in (('c', C, 82), ('n', N, 80)): Image.fromarray((np.clip(np.vstack(a), 0, 1) * 255 + .5).astype(np.uint8)).save(f'{out}/camp_{k}.webp', quality=q, method=6)

"""Sculpts a whole soldier and writes models/men.json. Needs numpy, scikit-image and fast-simplification.
     python3 tools/men/body.py            then  node tools/check.js --fix
Each layer is a solid of its own, described by distances, so cloth, skin and kit meet in clean edges: 0 shirt, 1 trousers, 2 skin and head, 4 straps, 5 pouches, 6 rice roll, 7 sandals.
Metres, y up, z forward, arms held out at 45 degrees. The joints below are the ones js/men.js poses."""
import json, base64, os, sys, numpy as np
from skimage.measure import marching_cubes
import fast_simplification as fs
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import head as H
from head import egg, rod, add, cut, ss, ball
NAMES = 'hips spine chest head armL foreL handL armR foreR handR legL shinL footL legR shinR footR'.split(); PAR = [-1, 0, 1, 2, 2, 4, 5, 2, 7, 8, 0, 10, 11, 0, 13, 14]
SH, EL, WR = np.array([.162, 1.365, -.008]), np.array([.362, 1.168, -.012]), np.array([.53, .98, .01]); HP, KN, AN = np.array([.086, .9, 0]), np.array([.1, .5, .014]), np.array([.105, .085, -.022]); mir = np.array([-1, 1, 1])
REST = [[0, .93, 0], [0, 1.04, 0], [0, 1.21, -.005], [0, 1.435, -.005], SH, EL, WR, SH * mir, EL * mir, WR * mir, HP, KN, AN, HP * mir, KN * mir, AN * mir]
un = lambda v: v / np.linalg.norm(v)
def half(p): return np.stack([abs(p[..., 0]), p[..., 1], p[..., 2]], -1)
def vh(i): i = i.astype(np.int64); n = (i[..., 0] * 374761393 + i[..., 1] * 668265263 + i[..., 2] * 2147483647 % 1000003) & 0xffffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffff) / 65535
def noise(p):
    i = np.floor(p); f = p - i; f = f * f * (3 - 2 * f); r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): r = r + vh(i + np.array([a, b, c])) * (f[..., 0] if a else 1 - f[..., 0]) * (f[..., 1] if b else 1 - f[..., 1]) * (f[..., 2] if c else 1 - f[..., 2])
    return r
ridge = lambda n: 1 - abs(n * 2 - 1)
def rings(s, th, f, skew=1.2):          # folds across a limb: s along it, th round it
    q = np.stack([s * f + skew * np.sin(th) + 1.3 * np.sin(th * 2 + 1), np.cos(th) * 1.1 + 7, np.sin(th) * 1.1 + 3], -1); return ridge(noise(q)) ** 1.5
def along(p, a, b): t = un(b - a); q = p - a; s = q @ t; f = un(np.array([0, 0, 1.]) - t * t[2]); g = np.cross(t, f); return s, np.arctan2(q @ f, q @ g)
def column(p, T):                       # an oval trunk whose width, depth and centre change with height
    y = p[..., 1]; a, b, c = [np.interp(y, T[:, 0], T[:, i]) for i in (1, 2, 3)]; x, z = p[..., 0], p[..., 2] - c; k = np.sqrt((x / a) ** 2 + (z / b) ** 2); g = np.sqrt((x / a ** 2) ** 2 + (z / b ** 2) ** 2) + 1e-6; return np.maximum(k * (k - 1) / g, -np.minimum(a, b)), k
smooth = lambda T: (lambda y: np.stack([y] + [np.convolve(np.pad(np.interp(y, T[:, 0], T[:, i]), 9, mode='edge'), np.ones(19) / 19, 'valid') for i in (1, 2, 3)], -1))(np.linspace(T[0, 0], T[-1, 0], 130))
TRUNK = smooth(np.array([[.78, .178, .136, .004], [.86, .172, .130, .004], [.95, .158, .120, .004], [1.05, .146, .112, .003], [1.15, .150, .112, .002], [1.25, .160, .115, -.002], [1.32, .160, .112, -.006], [1.37, .146, .098, -.010], [1.405, .108, .080, -.014], [1.435, .070, .066, -.014], [1.47, .058, .062, -.012]]))
def shirt(p, plain=0, fold=1):
    q = half(p); d, _ = column(p, TRUNK); th = np.arctan2(p[..., 0], p[..., 2]); y = p[..., 1]
    if fold:
        hem = ss(1.12, .84, y); d = d - hem * (.011 * np.sin(th * 7 + 3.5 * noise(p * 6) + .8 * np.sin(y * 9)) + .004)
        d = d - .017 * ss(1.0, 1.07, y) * ss(1.24, 1.12, y) * ridge(noise(np.stack([p[..., 0] * 5 + 9, y * 24 + p[..., 0] * 9 * np.sign(p[..., 0]), p[..., 2] * 5], -1))) ** 2     # slack above the belt
        d = d - .013 * ss(1.16, 1.3, y) * ridge(noise(np.stack([q[..., 0] * 16 + y * 9, y * 7 - q[..., 0] * 9, p[..., 2] * 9 + 4 * np.sign(p[..., 0])], -1))) ** 2                                   # pull from the armpits
    a, b = np.array([.142, 1.366, -.010]), WR + (EL - WR) * .10
    u = rod(q, a, EL, .057, .050); l = rod(q, EL, b, .050, .042)
    if fold:
        s, t = along(q, a, EL); L1 = np.linalg.norm(EL - a); u = u - .015 * (.35 + ss(.10, L1, s)) * rings(s + .3 * (p[..., 0] < 0), t, 26); s, t = along(q, EL, b); L2 = np.linalg.norm(b - EL); l = l - .015 * (.45 + ss(.09, 0, s) + ss(L2 - .11, L2, s)) * rings(s + .7 + .3 * (p[..., 0] < 0), t, 30)
    d = add(d, add(u, l, .022), .045)
    if plain: return d
    s = (q - EL) @ un(b - EL); L2 = np.linalg.norm(b - EL); d = np.maximum(d, s - L2 + .002 * np.sin(p[..., 2] * 90)); d = cut(d, rod(q, b - .05 * un(b - EL), b + .05 * un(b - EL), .034), .003)     # open cuffs
    d = np.maximum(d, .845 + .012 * np.sin(th * 2) - y); T2 = TRUNK - np.array([0, .012, .012, 0]); d = np.maximum(d, -np.maximum(column(p, T2)[0], y - .90))      # open hem
    d = np.maximum(d, y - 1.452 - .25 * (-p[..., 2] - .01)); return cut(d, egg(p, (0, 1.468, .000), (.053, .060, .055)), .004)
def collar(p):
    z, y = p[..., 2], p[..., 1]; up = y + .30 * z; r = np.sqrt((p[..., 0] / 1.02) ** 2 + (z + .008) ** 2) - (.0625 + .5 * np.maximum(1.448 - up, 0)); d = np.maximum(abs(r) - .0042, abs(up - 1.448) - .017); return cut(d, np.where(z > 0, abs(p[..., 0]) - .010 - .55 * np.maximum(up - 1.436, 0), 1.), .002)
SEAT = smooth(np.array([[.74, .120, .100, .0], [.80, .134, .096, -.004], [.88, .138, .098, -.008], [.96, .126, .090, -.004], [1.02, .114, .082, 0]])); HEM = np.array([.104, .150, -.018])
def trousers(p):
    q = half(p); d = np.maximum(column(p, SEAT)[0], np.maximum(.775 - p[..., 1], p[..., 1] - 1.01)); a = np.array([.080, .86, -.002]); sd = .4 * (p[..., 0] < 0)
    s, t = along(q, a, KN); L1 = np.linalg.norm(KN - a); u = rod(q, a, KN, .078, .066) - .020 * (.25 + ss(L1 - .16, L1, s) + .7 * ss(.16, .02, s)) * rings(s + sd, t, 21, 1.6)
    s, t = along(q, KN, HEM); L2 = np.linalg.norm(HEM - KN); l = rod(q, KN, HEM, .066, .066) - .021 * (.35 + ss(.14, 0, s) + 1.1 * ss(L2 - .14, L2, s)) * rings(s + 1.7 + sd, t, 22, 1.6)
    d = add(add(u, l, .02), d, .035); d = np.maximum(d, .150 + .010 * np.sin(p[..., 2] * 40) - p[..., 1]); return cut(d, rod(q, HEM - [0, .05, 0], HEM + [0, .035, 0], .056), .004)
T1 = un(WR - EL); FW = un(np.array([0, 0, 1.]) - T1 * T1[2]); PM = np.cross(FW, T1); PM = PM * -np.sign(PM[0]); GRIP = .090 * T1 + .030 * PM      # along the hand, towards the thumb, out of the palm. GRIP: the middle of what he holds
def arm(p):
    q = half(p); d = rod(q, SH + (EL - SH) * .1, EL, .043, .035); m = EL + T1 * .075; d = add(d, rod(q, EL, m, .034, .037), .02); d = add(d, rod(q, m, WR, .036, .0215), .03)
    h = np.stack([(q - WR) @ T1, (q - WR) @ FW, (q - WR) @ PM], -1)
    k = abs(h - np.array([.047, .001, .001])) - np.array([.034, .030, .004]); b = np.sqrt((np.maximum(k, 0) ** 2).sum(-1)) + np.minimum(k.max(-1), 0) - .0095; hand = add(rod(h, (-.01, 0, 0), (.02, 0, 0), .021, .020), b, .022)
    hand = add(hand, egg(h, (.028, .024, .010), (.026, .015, .014)), .012)
    for f, r, k in ((.0290, .0088, 0), (.0098, .0092, .004), (-.0095, .0088, .001), (-.0280, .0078, -.006)):
        c = [(.080 + k * .5, f, .000), (.112 + k, f, .012), (.114 + k, f * .97, .038), (.090 + k * .5, f * .95, .050)]; g = np.minimum(np.minimum(rod(h, c[0], c[1], r * 1.06, r), rod(h, c[1], c[2], r, r * .94)), rod(h, c[2], c[3], r * .94, r * .82)); hand = np.where(h[..., 2] < .010, add(hand, g, .006), np.minimum(hand, g))
    g = np.minimum(rod(h, (.026, .030, .012), (.060, .047, .026), .0120, .0100), rod(h, (.060, .047, .026), (.092, .036, .046), .0100, .0082)); hand = add(hand, g, .007); return add(d, hand, .012)
def foot(p):
    q = half(p); d = add(rod(q, (.102, .40, -.012), (.105, .24, -.022), .047, .040), rod(q, (.105, .24, -.022), (.105, .10, -.026), .040, .028), .03)
    f = egg(q, (.105, .042, -.052), (.028, .032, .032)); f = add(f, rod(q, (.105, .072, -.020), (.106, .036, .070), .031, .022), .02); f = add(f, egg(q, (.107, .030, .078), (.041, .020, .040)), .02)
    for i, (x, z, r) in enumerate(((.084, .140, .0128), (.1025, .140, .0098), (.117, .134, .0092), (.130, .124, .0088), (.142, .111, .0085))): f = add(f, rod(q, (x * .6 + .043, .026, .085), (x, .0215, z), r * 1.1, r), .004)
    f = add(f, egg(q, (.076, .078, -.022), (.010, .012, .011)), .01); f = add(f, egg(q, (.134, .070, -.026), (.010, .012, .011)), .01); return add(d, f, .02)
def sandal(p):
    q = half(p); z = q[..., 2]; c = .106 + .004 * np.sin((z + .09) * 14); w = .034 + .012 * ss(-.02, .09, z) - .004 * ss(.10, .16, z); e = np.sqrt((np.maximum(abs(z - .036) - .070, 0) / .050) ** 2 + ((q[..., 0] - c) / w) ** 2); sole = np.maximum((e - 1) * .032, abs(q[..., 1] - .0045) - .0075)
    s = foot(p) - .0035; tilt = z + .45 * (q[..., 1] - .05); st = np.maximum(s, np.minimum(np.minimum(abs(z - .066 - .30 * (q[..., 0] - .106)) - .0085, abs(z - .066 + .55 * (q[..., 0] - .106)) - .0085), np.minimum(abs(tilt + .018) - .008, np.maximum(abs(q[..., 1] - .068) - .007, z + .02)))); st = np.maximum(st, q[..., 1] - .092); return np.minimum(sole, np.maximum(st, -foot(p) - .003))
over = lambda p, o: shirt(p, 1) - o
def straps(p):
    x, y = abs(p[..., 0]), p[..., 1]; r = np.minimum(np.maximum(abs(x - .084) - .017, 1.17 - y), np.maximum(abs(y - 1.085 - .06 * p[..., 2]) - .021, x - .30)); r = np.minimum(r, np.maximum(abs(y - 1.235) - .013, np.where(p[..., 2] < 0, x - .10, 1.))); d = over(p, .0075); return np.maximum(np.maximum(d, -d - .010), r)
def box(p, c, h, r, yaw=0, tip=0):
    q = p - np.array(c); s, k = np.sin(yaw), np.cos(yaw); q = np.stack([q[..., 0] * k - q[..., 2] * s, q[..., 1], q[..., 0] * s + q[..., 2] * k], -1); s, k = np.sin(tip), np.cos(tip); q = np.stack([q[..., 0], q[..., 1] * k + q[..., 2] * s, q[..., 2] * k - q[..., 1] * s], -1); e = abs(q) - np.array(h) + r; return np.sqrt((np.maximum(e, 0) ** 2).sum(-1)) + np.minimum(e.max(-1), 0) - r, q
def pouches(p):
    d = 9.
    for c, w, yaw in (((0, 1.150, .137), .036, 0), ((.078, 1.150, .120), .036, .50), ((-.078, 1.150, .120), .036, -.50), ((.135, 1.138, .070), .024, 1.10), ((-.135, 1.138, .070), .024, -1.10)):
        h = .078 if w > .03 else .046; b, q = box(p, c, (w, h, .019), .009, yaw); b = b - .003 * np.sin(q[..., 1] * 55 + c[0] * 40) * ss(.03, -.03, q[..., 1]); f, _ = box(p, np.array(c) + [0, h * .60, 0], (w + .003, h * .42, .0225), .008, yaw); t, _ = box(p, np.array(c) + [0, h * .05, 0], (.006, h * .34, .0245), .003, yaw); d = np.minimum(d, np.minimum(np.minimum(b, f), t))
    return d
W = np.array([[.105, 1.395, .050], [.066, 1.33, .108], [0, 1.262, .137], [-.075, 1.19, .150], [-.140, 1.10, .112], [-.178, 1.02, .030], [-.165, 1.005, -.060], [-.100, 1.055, -.124], [0, 1.17, -.140], [.075, 1.29, -.130], [.118, 1.385, -.070], [.128, 1.428, -.010]])
def loop(W, n=90):
    from numpy.fft import fft, ifft; t = np.arange(n) / n * len(W); o = []
    for x in t: i = int(x); u = x - i; a, b, c, d = [W[(i + k) % len(W)] for k in (-1, 0, 1, 2)]; o.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(o)
LP = loop(W)
def roll(p):
    d = np.full(p.shape[:-1], 9.); at = np.zeros(p.shape[:-1]); n = len(LP)
    for i in range(n): a, b = LP[i], LP[(i + 1) % n]; t = np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1); e = H.L(p - a - t[..., None] * (b - a)); m = e < d; d = np.where(m, e, d); at = np.where(m, i + t, at)
    r = .031 + .003 * np.sin(at * 1.05) - .010 * np.exp(-((at % 15 - 7.5) / .9) ** 2); return np.maximum(d - r, -over(p, -.012))
# ---- from solids to skins ----
SKELETON = dict(zip(NAMES, range(16)))
def trunkW(p): y = p[:, 1]; w = np.zeros((len(p), 16)); c = ss(1.06, 1.22, y); s = ss(.95, 1.06, y) * (1 - c); w[:, 2] = c; w[:, 1] = s; w[:, 0] = 1 - c - s; return w
def give(w, i, k): w *= 1 - k[:, None]; w[:, i] += k; return w
def weights(id_, p, part):
    w = trunkW(p); q = half(p); L = p[:, 0] > 0; bis = un(un(EL - SH) + T1)
    if part in ('shirt', 'arm'):
        k = ss(-.035, .065, (q - SH) @ un(EL - SH)) * (ss(1.0, 1.28, column(p, TRUNK)[1]) if part == 'shirt' else 1); e = ss(-.045, .045, (q - EL) @ bis); h = ss(-.018, .016, (q - WR) @ T1)
        for sd, o in ((L, 4), (~L, 7)): give(w, o, k * sd); give(w, o + 1, e * sd * (k > .5)); give(w, o + 2, h * sd * (part == 'arm'))
    if part == 'shirt': k = ss(.96, .81, p[:, 1]) * (.80 + .20 * ss(-.05, .06, p[:, 2])); l = ss(-.045, .045, p[:, 0]); w *= 1 - k[:, None]; w[:, 10] += k * l; w[:, 13] += k * (1 - l)
    if part in ('trousers', 'foot'):
        k = ss(.95, .81, p[:, 1]); l = ss(-.022, .022, p[:, 0]); base = w * (1 - k[:, None]); base[:, 10] += k * l; base[:, 13] += k * (1 - l); w = base; e = ss(.550, .450, p[:, 1]); f = ss(.125, .080, p[:, 1]) * (part == 'foot')
        for sd, o in ((L, 10), (~L, 13)): give(w, o + 1, e * sd); give(w, o + 2, f * sd)
    return w
PARTS = [  # name, solid, id, box, voxel, triangles, which joints
    ('shirt', shirt, 0, ((-.60, .80, -.20), (.60, 1.50, .20)), .0052, 3600, 'shirt'), ('collar', collar, 0, ((-.10, 1.38, -.10), (.10, 1.50, .10)), .0028, 330, 'trunk'), ('trousers', trousers, 1, ((-.23, .11, -.18), (.23, 1.04, .18)), .0052, 3000, 'trousers'),
    ('arms', arm, 2, ((-.70, .82, -.09), (.70, 1.42, .11)), .0033, 2900, 'arm'), ('feet', foot, 2, ((-.17, -.01, -.10), (.17, .30, .17)), .0033, 1000, 'foot'), ('straps', straps, 4, ((-.26, 1.03, -.20), (.26, 1.47, .20)), .0036, 800, 'trunk'),
    ('pouches', pouches, 5, ((-.19, 1.04, -.02), (.19, 1.26, .18)), .0036, 900, 'trunk'), ('roll', roll, 6, ((-.25, .94, -.21), (.22, 1.49, .21)), .0050, 800, 'trunk'), ('sandals', sandal, 7, ((-.17, -.01, -.11), (.17, .11, .19)), .0030, 900, 'foot')]
ALL = lambda p: np.minimum.reduce([f(p) for _, f, *_ in PARTS] + [H.head(p - H.C)])
def field(f, lo, n, h):
    o = []
    for z0 in range(0, n[2], 8): g = np.stack(np.meshgrid(*[lo[i] + h * np.arange(n[i]) if i < 2 else lo[2] + h * np.arange(z0, min(z0 + 8, n[2])) for i in range(3)], indexing='ij'), -1); o.append(f(g).astype(np.float32))
    return np.concatenate(o, 2)
def make(a):
    name, f, id_, (lo, hi), h, tris, part = a; lo, hi = np.array(lo), np.array(hi); n = np.ceil((hi - lo) / h).astype(int) + 1; D = field(f, lo, n, h); v, t, _, _ = marching_cubes(D, 0); v = (v * h + lo).astype(np.float32); t = t.astype(np.int64)
    if len(t) > tris: v, t = fs.simplify(v, t.astype(np.int32), target_count=tris, agg=3)
    v = v.astype(float); e = h * .5; N = np.stack([f(v + np.eye(3)[i] * e) - f(v - np.eye(3)[i] * e) for i in range(3)], -1); N /= H.L(N)[:, None] + 1e-9; fn = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); t = t[:, ::-1] if np.einsum('ij,ij->', fn, N[t[:, 0]]) < 0 else t
    ao = np.clip(1 - sum(np.clip(k - ALL(v + N * k), 0, None) * w for k, w in ((.008, 26), (.02, 15), (.05, 6), (.10, 2))), .18, 1); print(name, len(v), len(t), flush=True); return v, N, ao, np.full(len(v), id_), weights(id_, v, part), t
if __name__ == '__main__':
    from multiprocessing import Pool
    with Pool(4) as P: R = P.map(make, PARTS, 1)
    w = np.zeros((len(H.P), 16)); k = ss(1.415, 1.475, H.P[:, 1]); w[:, 3] = k; w[:, 2] = 1 - k; h0 = sum(len(r[0]) for r in R); R.append((H.P, H.N, H.ao, np.full(len(H.P), 2), w, H.F))
    off = np.cumsum([0] + [len(r[0]) for r in R]); p, N, ao, id_, w = [np.concatenate([r[i] for r in R]) for i in range(5)]; I = np.concatenate([r[5] + o for r, o in zip(R, off)])
    # the same man for far away: points that share a small cell become one of them
    pid = np.concatenate([np.full(len(r[0]), i) for i, r in enumerate(R)]); cell = np.where(np.isin(pid, (3, 4, 8, 9)), .030, .042); key = np.c_[pid, np.floor(p / cell[:, None]), (N[:, 2] > 0) * (pid != 9)]; _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); rep = np.zeros(inv.max() + 1, int); best = np.full(inv.max() + 1, 9.); mid = np.stack([np.bincount(inv, p[:, i]) for i in range(3)], -1) / np.bincount(inv)[:, None]
    for i, d in enumerate(H.L(p - mid[inv])):
        if d < best[inv[i]]: best[inv[i]] = d; rep[inv[i]] = i
    J = rep[inv[I]]; J = J[(J[:, 0] != J[:, 1]) & (J[:, 1] != J[:, 2]) & (J[:, 0] != J[:, 2])]; J = J[np.unique(np.sort(J, 1), axis=0, return_index=True)[1]]
    o = np.argsort(-w, 1)[:, :4]; sw = np.take_along_axis(w, o, 1); sw /= sw.sum(1, keepdims=True); q = np.round(sw * 255).astype(int); q[:, 0] += 255 - q.sum(1)
    lo = p.min(0); s = float((p - lo).max()); b = lambda x, t: base64.b64encode(np.ascontiguousarray(x).astype(t).tobytes()).decode(); f = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../models/men.json')
    json.dump(dict(n=len(p), h0=h0, lo=[float(x) for x in lo], s=s, grip=[float(x) for x in GRIP], p=b(np.round((p - lo) / s * 65535), np.uint16), nm=b(np.round(N * 127), np.int8), id=b(id_, np.uint8), ao=b(np.round(ao * 255), np.uint8), si=b(o, np.uint8), sw=b(q, np.uint8), i=b(I, np.uint16), j=b(J, np.uint16), rest=[[float(x) for x in r] for r in REST], par=PAR, names=NAMES), open(f, 'w'), separators=(',', ':'))
    print('points', len(p), 'near', len(I), 'far', len(J), 'bytes', os.path.getsize(f))

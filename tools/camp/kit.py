# Shapes for the camps. Metres, y up, the ground at 0, and the front of a building faces +z.
import numpy as np, math
THATCH, FRINGE, MAT, MUD, BAMBOO, WOOD, CLOTH, PALM, EARTH, PLAIN, HANG, FLAG, EMBER, STUCCO, TILE, TIN = range(16)      # the first ten and the last three are the tiles; HANG and FLAG are cloth that moves, EMBER glows
R = np.random.default_rng(7); A = np.array; rr = lambda a, b: float(R.uniform(a, b)); PARTS = []; MODELS = {}; GID = [0, None]
def seed(n):
    R.bit_generator.state = np.random.default_rng(n).bit_generator.state
def model(name, **o):
    def deco(f):
        def run(): global PARTS; PARTS = []; seed(sum(map(ord, name))); f(); return PARTS, o
        MODELS[name] = run; return f
    return deco
def one(f):      # whatever f adds is one piece when the building breaks up. Big sheets are cracked into slabs later, in pack.py
    def g(*a, **k):
        if GID[1] is not None: return f(*a, **k)
        GID[0] += 1; GID[1] = GID[0]
        try: return f(*a, **k)
        finally: GID[1] = None
    return g
norm = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
_g = np.random.default_rng(5).uniform(-1, 1, (64, 64, 64))
def noise3(p, f=1.):      # smooth lumps, -1 to 1
    p = np.asarray(p, float) * f + 100; i = np.floor(p).astype(int); u = p - i; u = u * u * (3 - 2 * u); o = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): o = o + _g[(i[..., 0] + a) % 64, (i[..., 1] + b) % 64, (i[..., 2] + c) % 64] * (u[..., 0] if a else 1 - u[..., 0]) * (u[..., 1] if b else 1 - u[..., 1]) * (u[..., 2] if c else 1 - u[..., 2])
    return o
def add(V, F, UV, layer, tint=(1, 1, 1), N=None, loose=False, fine=False, stay=False):
    # stay: part of the ground, left where it is when everything else is blown away
    # loose: ragged cut-outs that throw no shadow of their own. fine: small stuff left out on phones
    V = A(V, float); F = A(F, int); UV = A(UV, float); T = np.broadcast_to(A(tint, float), (len(V), 3)).copy()
    if N is None:
        fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); _, w = np.unique(np.round(V, 4), axis=0, return_inverse=True); w = w.reshape(-1); acc = np.zeros((w.max() + 1, 3))
        for k in range(3): np.add.at(acc, w[F[:, k]], fn)
        N = norm(acc[w])
    if GID[1] is None: GID[0] += 1
    PARTS.append(dict(V=V, F=F, UV=UV, N=A(N, float), T=T, L=np.full(len(V), layer), loose=loose, fine=fine, stay=stay, g=GID[0])); return PARTS[-1]
def gridF(nu, nv, flip=False):      # nu, nv: points. Winding faces cross(du, dv)
    a = np.arange(nu * nv).reshape(nv, nu); q = [a[:-1, :-1], a[:-1, 1:], a[1:, 1:], a[1:, :-1]]; q = [x.ravel() for x in q]; F = np.r_[np.c_[q[0], q[1], q[2]], np.c_[q[0], q[2], q[3]]]; return F[:, ::-1] if flip else F
def frame(d): d = norm(A(d, float)); s = norm(np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0))); return s, np.cross(s, d)
@one
def tube(P, r, layer=BAMBOO, tint=(1, 1, 1), sides=6, cap=True, tile=1.2, tip=None, **k):
    P = A(P, float); n = len(P); r = np.broadcast_to(A(r, float), (n,)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; s, t = frame(P[-1] - P[0]); a = np.arange(sides + 1) / sides * 2 * np.pi; ring = np.cos(a)[:, None] * s + np.sin(a)[:, None] * t
    V = (P[:, None] + ring[None] * r[:, None, None]); o = rr(0, 1); w = max(1, round(2 * np.pi * r.max() / tile * 2)) / 2
    if tip is not None: V[-1] += norm(P[-1] - P[0]) * ((np.cos(a) * tip)[:, None])      # cut on the slant, for a sharp end
    UV = np.stack(np.broadcast_arrays((a / 2 / np.pi * w)[None], (L / tile + o)[:, None]), -1).reshape(-1, 2); add(V.reshape(-1, 3), gridF(sides + 1, n, True), UV, layer, tint, **k)
    if cap:
        for e, fl in ((0, True), (n - 1, False)): c = V[e, :-1]; add(c, [(0, i, i + 1) if fl else (0, i + 1, i) for i in range(1, sides - 1)], np.c_[c[:, 0], c[:, 1]] * .3, PLAIN if layer == BAMBOO else layer, A(tint) * (.95, .86, .60) if layer == BAMBOO else A(tint) * 1.1, **k)
def pole(a, b, r=.04, layer=BAMBOO, tint=None, bend=.012, sides=6, seg=2, taper=.82, **k):
    a, b = A(a, float), A(b, float); L = np.linalg.norm(b - a); s, t = frame(b - a); q = rr(0, 6.28); d = (s * math.cos(q) + t * math.sin(q)) * L * bend * rr(.3, 1.6); u = np.linspace(0, 1, seg + 1); tube(a + (b - a) * u[:, None] + d * np.sin(np.pi * u)[:, None], r * (1 - (1 - taper) * u), layer, bam() if tint is None else tint, sides, **k)
def bam(k=1): v = rr(.66, .98) * k; g = rr(0, 1); return A((v, v * (.93 + .04 * g), v * (.90 + .18 * g)))      # no two poles have weathered alike
def lash(p, d, r=.055, w=.09, **k): p = A(p, float); d = norm(A(d, float)); tube([p - d * w / 2, p, p + d * w / 2], [r, r * 1.12, r], CLOTH, A((.44, .37, .25)) * rr(.8, 1.2), 5, False, .25, fine=True, **k)
@one
def box(c, h, layer=WOOD, tint=(1, 1, 1), rot=None, tile=1., **k):      # centre, half sizes
    M = np.eye(3) if rot is None else rot; c = A(c, float); long = int(np.argmax(h))
    for ax in range(3):
        for sg in (-1, 1):
            u, v = [(1, 2), (2, 0), (0, 1)][ax]; q = []
            for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)): p = np.zeros(3); p[ax] = sg * h[ax]; p[u] = su * h[u]; p[v] = sv * h[v]; q.append(p)
            q = A(q); a, b = (u, v) if v == long else (v, u); n = np.zeros(3); n[ax] = sg; add(q @ M.T + c, [(0, 1, 2), (0, 2, 3)] if sg > 0 else [(0, 2, 1), (0, 3, 2)], np.c_[q[:, a], q[:, b]] / tile + rr(0, 1), layer, tint, np.repeat([M @ n], 4, 0), **k)
def rot(x=0, y=0, z=0):
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z); return A([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ A([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]) @ A([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
def lathe(pts, at=(0, 0, 0), sides=12, layer=PLAIN, tint=(1, 1, 1), squash=(1, 1), wob=0, tile=.6, M=None, **k):      # (radius, height) from the bottom up
    p = A(pts, float); a = np.arange(sides + 1) / sides * 2 * np.pi; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; V = np.stack([np.cos(a)[None] * p[:, :1] * squash[0], np.repeat(p[:, 1:2], sides + 1, 1), np.sin(a)[None] * p[:, :1] * squash[1]], -1)
    if wob: V = V + (noise3(V, 2.1) * wob)[..., None] * A((1, .4, 1)); V[:, -1] = V[:, 0]
    V = V.reshape(-1, 3); V = V if M is None else V @ M.T; add(V + A(at), gridF(sides + 1, len(p), True), np.stack(np.broadcast_arrays((a / 2 / np.pi * max(1, round(2 * np.pi * p[:, 0].max() / tile)))[None], (L / tile)[:, None]), -1).reshape(-1, 2), layer, tint, **k)
EARS = True
@one
def bag(c, yaw=0, size=(.29, .100, .17), tint=None, tilt=0, **k):      # a filled sandbag, slumped flat underneath, its corners drawn out and its neck tied off at one end
    nu, nv = 9, 6; a = np.linspace(0, 2 * np.pi, nu); b = np.linspace(-np.pi / 2, np.pi / 2, nv); sg = lambda x, e: np.sign(x) * np.abs(x) ** e; B, AA = np.meshgrid(b, a, indexing='ij'); V = np.stack([sg(np.cos(B), .45) * sg(np.cos(AA), .55) * size[0], sg(np.sin(B), .7) * size[1], sg(np.cos(B), .45) * sg(np.sin(AA), .6) * size[2]], -1); V[..., 1] *= np.where(V[..., 1] < 0, .8, 1) * (1 - .34 * np.abs(np.cos(AA)) ** 5) * (1 + .10 * np.sin(AA * 2 + rr(0, 6))); V[..., 2] *= 1 - .20 * np.clip(np.cos(AA), 0, 1) ** 6; nk = V[nv // 2, 0].copy(); V += (noise3(V + rr(0, 50), 5) * .018)[..., None]; V[:, -1] = V[:, 0]; Q = rot(tilt, yaw, rr(-.05, .05)).T; V = V.reshape(-1, 3) @ Q + A(c)
    v = rr(.44, .66); t = A((v, v * rr(.90, .97), v * rr(.68, .80))); low = np.clip(.5 - (V[:, 1] - c[1]) / size[1] * .9, 0, .75)[:, None]; add(V, gridF(nu, nv, True), np.stack([AA / 6.283 * 2, B / 3.14 + .5], -1).reshape(-1, 2) * .5 + rr(0, 1), CLOTH, t * (1 - low) + A((.42, .27, .17)) * low if tint is None else tint, **k)
    if EARS: e = nk + (-.02, 0, 0); u = A([e + (0, .020, .030), e + (0, .020, -.030), e + (.085, -.012 + rr(-.02, .02), .058), e + (.085, .012, -.058), e + (0, -.022, 0)]) @ Q + A(c); add(u, [(0, 2, 3), (0, 3, 1), (4, 3, 2), (4, 1, 3), (4, 2, 0)], [(0, 0), (.1, 0), (0, .1), (.1, .1), (.05, 0)], CLOTH, (t if tint is None else A(tint)) * .86, fine=True)
def bags(path, rows, y=0, inset=.02, **k):      # a wall of bags laid like bricks along a path
    P = A(path, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; L = d[-1]
    for j in range(rows):
        s = .27 + (j % 2) * .27 + rr(-.03, .03)
        while s < L - .2 + (j % 2) * .1: q = [np.interp(s, d, P[:, i]) for i in (0, 1)]; e = [np.interp(min(s + .1, L), d, P[:, i]) - np.interp(max(s - .1, 0), d, P[:, i]) for i in (0, 1)]; bag((q[0] + rr(-.02, .02), y + .085 + j * .165, q[1] + rr(-.03, .03) - inset * j), -math.atan2(e[1], e[0]) + rr(-.09, .09), **k); s += .54 + rr(-.03, .05)
@one
def wall(a, b, y0, y1, layer=MAT, holes=(), tint=(1, 1, 1), thick=.07, step=.62, lump=0., tile=.8, top=None, ytop=None):
    # a wall from a to b (x, z), its outside on the right hand as you walk. holes: (from, to, bottom, top) in metres along and up. top: a function giving the height along it, for gables
    a, b = A(a, float), A(b, float); L = float(np.linalg.norm(b - a)); d = (b - a) / L; n = A((d[1], -d[0])) * -1; cuts = lambda lo, hi, xs: np.unique(np.round(np.concatenate([np.linspace(lo, hi, max(2, int((hi - lo) / step) + 1))] + [A([x for x in xs if lo < x < hi])]), 4)); S = cuts(0, L, [h[i] for h in holes for i in (0, 1)]); H = cuts(y0, y1, [h[i] for h in holes for i in (2, 3)]); o = rr(0, 1); T = A(tint, float); open_ = lambda s, y: any(h[0] < s < h[1] and h[2] < y < h[3] for h in holes); tp = top or (lambda s: y1)
    def P(s, y, side):
        y = y0 + (y - y0) * (tp(s) - y0) / (y1 - y0); q = a + d * s + n * side * thick / 2; p = A((q[0], y, q[1])); return p + A((n[0], 0, n[1])) * side * (lump * noise3(p, 1.7) + (lump * 1.2 * max(0, 1 - (y - y0) / .5)))
    for side in (1, -1):
        V = A([P(s, y, side) for y in H for s in S]); idx = [(j, i) for j in range(len(H) - 1) for i in range(len(S) - 1) if not open_((S[i] + S[i + 1]) / 2, (H[j] + H[j + 1]) / 2)]; w = len(S); F = []
        for j, i in idx: q = (j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i); F += [(q[0], q[1], q[2]), (q[0], q[2], q[3])] if side < 0 else [(q[0], q[2], q[1]), (q[0], q[3], q[2])]
        fn = A((n[0], 0, n[1])) * side; F = A(F); t0 = np.cross(V[F[0, 1]] - V[F[0, 0]], V[F[0, 2]] - V[F[0, 0]]); F = F if t0 @ fn > 0 else F[:, ::-1]; add(V, F, [(s / tile + o, -y / tile) for y in H for s in S], layer, T * (1 if side > 0 else .8))
    for h in holes:      # the thickness of the wall shows in the openings
        for (s0, q0), (s1, q1) in (((h[0], h[2]), (h[0], h[3])), ((h[1], h[2]), (h[1], h[3])), ((h[0], h[3]), (h[1], h[3])), ((h[0], h[2]), (h[1], h[2]))):
            if q0 <= y0 + .01 and q1 <= y0 + .01: continue
            add([P(s0, q0, 1), P(s0, q0, -1), P(s1, q1, -1), P(s1, q1, 1)], [(0, 1, 2), (0, 2, 3)], [(0, 0), (.1, 0), (.1, 1), (0, 1)], WOOD if layer != MUD else MUD, T * .8)

# ---------- straw and palm leaf ----------
def strip(p, down, side, out, L, w, layer=FRINGE, tint=(1, 1, 1), lift=(.0, .03, .09), droop=0., cols=2, v=(0, 1), fine=False, wide=None):
    # one hank: tied at p, lying down the slope, its loose end standing off
    down, side, out = norm(A(down, float)), norm(A(side, float)), norm(A(out, float)); n = len(lift); u0 = rr(0, 1); V, UV, N = [], [], []; tile = wide or (1.0 if layer == FRINGE else 1.15)
    for j in range(n):
        t = j / (n - 1)
        for i in range(cols + 1): s = i / cols - .5; V.append(A(p, float) + down * L * t + side * w * s * (1 + .10 * t) + out * (lift[j] - .02 * (2 * s) ** 2 * t) + A((0, -1, 0)) * droop * t * t); UV.append((u0 + (s + .5) * w / tile, v[0] + (v[1] - v[0]) * t)); N.append(out + side * s * .55 + down * (.10 + .15 * t))
    F = gridF(cols + 1, n); V = A(V); f = np.cross(V[F[0, 1]] - V[F[0, 0]], V[F[0, 2]] - V[F[0, 0]]); add(V, F if f @ out > 0 else F[:, ::-1], UV, layer, tint, norm(A(N)), loose=True, fine=fine)
straw = lambda k=1.: (lambda v, g: A((v, v * (.98 - .02 * g), v * (.93 - .10 * g))))(rr(.90, 1.08) * k, rr(0, 1))
def slope(EL, ER, RR_, RL, thick=.17, rows=None, leaf=FRINGE, tone=1., shag=1., sag=.05, eave=.34, under=True, sheet=None, dens=1.):
    # one side of a roof, corners seen from outside: eave left, eave right, ridge right, ridge left
    EL, ER, RR_, RL = [A(v, float) for v in (EL, ER, RR_, RL)]; at = lambda s, t: (RL + (RR_ - RL) * s) * (1 - t) + (EL + (ER - EL) * s) * t; out = norm(np.cross(ER - EL, (RL + RR_) / 2 - EL)); out = out if out[1] > 0 else -out; down = norm((EL + ER) / 2 - (RL + RR_) / 2); L = float(np.linalg.norm((EL + ER) / 2 - (RL + RR_) / 2)); We, Wr = np.linalg.norm(ER - EL), np.linalg.norm(RR_ - RL); side = norm(ER - EL); layer = sheet if sheet is not None else THATCH
    nu, nv = max(3, int(max(We, Wr) / .62) + 1), max(3, int(L / .42) + 1); S, T = np.linspace(0, 1, nu), np.linspace(0, 1, nv)
    def surf(s, t, h): p = at(s, t); ends = min(s, 1 - s) * We; return p + out * (h * (1 + .35 * float(noise3(p, 1.1)) * shag) - sag * L * .22 * math.sin(math.pi * t) + .035 * shag * float(noise3(p, 2.6))) + A((0, -1, 0)) * .02 * math.sin(math.pi * s) * We * sag * 4
    V = A([surf(s, t, thick) for t in T for s in S]); o = rr(0, 1); W = lambda t: Wr + (We - Wr) * t; UV = [((s - .5) * W(t) / 1.05 + o, t * L / 1.05) for t in T for s in S]; F = gridF(nu, nv); f = np.cross(V[F[0, 1]] - V[F[0, 0]], V[F[0, 2]] - V[F[0, 0]]); ok = f @ out > 0 or np.linalg.norm(f) < 1e-9 and np.cross(V[F[-1, 1]] - V[F[-1, 0]], V[F[-1, 2]] - V[F[-1, 0]]) @ out > 0; tone_ = tone * rr(.92, 1.06); T3 = A([straw(tone_) * .5 + .5 * tone_ for _ in V]); GID[0] += 1; GID[1] = GID[0]; add(V, F if ok else F[:, ::-1], UV, layer, T3)
    if under:
        V2 = A([surf(s, t, 0) for t in T[::1] for s in S]); add(V2, F[:, ::-1] if ok else F, UV, PALM if leaf == PALM else THATCH, (.62, .56, .48)); E = np.r_[V[-nu:], V2[-nu:]]; g = gridF(nu, 2); fe = np.cross(E[g[0, 1]] - E[g[0, 0]], E[g[0, 2]] - E[g[0, 0]]); add(E, g if fe @ down > 0 else g[:, ::-1], [(s * We / 1.0, k * .12) for k in (0, 1) for s in S], THATCH, (.72 * tone,) * 3)
    GID[1] = None; n = rows or max(3, round(L / .50)); tile = 1.0 if leaf == FRINGE else 1.15
    for j in range(n):      # laid in long courses from the eave up, each lapping the one below, so from the air it is one combed surface with a few soft lines
        t0, t1 = max(0., (j - .45) / n), min((j + 1.10) / n, .985); Wj = W((t0 + t1) / 2); x = -rr(0, 1.8)
        while x < Wj:
            w = rr(2.4, 3.8); a, b = max(0., x) / Wj, min(Wj, x + w * 1.3) / Wj; x += w
            if (b - a) * Wj < .4: continue
            m = max(2, int((b - a) * Wj / .55) + 1); u0, c = rr(0, 1), straw(tone * rr(.98, 1.02)) * .28 + .72 * tone; e = [rr(-.05, .05) / L for _ in range(m)]; kk = shag * rr(.8, 1.2); V, UV, N = [], [], []
            for q in range(4):
                for i in range(m): s = a + (b - a) * i / (m - 1); t = t0 + (t1 + e[i] - t0) * q / 3; V.append(surf(s, min(t, .99), thick) + out * (.008 + .024 * kk * (q / 3) ** 1.5)); UV.append((u0 + s * Wj / tile, q / 3 * .985)); N.append(out + down * .10 * (q / 3))
            F = gridF(m, 4); V = A(V); f = np.cross(V[F[0, 1]] - V[F[0, 0]], V[F[0, 2]] - V[F[0, 0]]); add(V, F if f @ out > 0 else F[:, ::-1], UV, leaf, c, norm(A(N)), loose=True)
    m = max(2, int(We / .55 * dens))
    for lay in range(2):      # the eave: long loose ends hanging past the edge
        for i in range(m): s = np.clip((i + .5 + rr(-.3, .3)) / m, .01, .99); p = surf(s, .965 - .04 * lay, thick * (.95 - .5 * (lay == 0))); strip(p, down + side * rr(-.08, .08), side, out, eave * rr(.75, 1.3) + .1, We / m * rr(1.05, 1.5), leaf, straw(tone * (.80 if lay == 0 else 1.)), (0, .012, -.03), droop=.10 * shag, fine=lay == 0 and i % 2 == 1)
    return at, out, down
def ridge(a, b, r=.15, tone=1., leaf=FRINGE, sticks=True, side=(0, 0, 1), pitch=1.):
    a, b, side = A(a, float), A(b, float), A(side, float); L = np.linalg.norm(b - a); n = max(3, int(L / .5)); d = (b - a) / L; P = A([a + (b - a) * i / n + (0, .02 * math.sin(i * 1.9) + .03 * math.sin(math.pi * i / n) * -1, 0) for i in range(n + 1)]); add_ = lambda q: None; tube(P, [r * rr(.88, 1.12) for _ in P], THATCH, straw(tone) * .70, 8, True, 1.)
    m = max(2, int(L / .5))
    for i in range(m):
        for sg in (-1, 1): c = a + d * L * (i + .5 + rr(-.2, .2)) / m + (0, r * 1.02, 0) + side * sg * r * .04; dn = norm(side * sg + A((0, -pitch, 0))); strip(c, dn, d, norm(A((0, 1, 0)) * 1 / max(pitch, .4) + side * sg), rr(.58, .78), L / m * rr(1.3, 1.8), leaf, straw(tone * .92), (.012, .055, .03))
    if sticks:
        for i in range(max(2, int(L / 1.15))):
            c = a + d * (L * (i + .5) / max(2, int(L / 1.15)) + rr(-.1, .1)) + (0, r * 1.2, 0)
            for sg in (-1, 1): q = norm(side * sg + A((0, pitch, 0))); pole(c - q * -.24 + d * sg * .03, c + q * -.72 + (0, .06, 0) + d * rr(-.05, .05), .020, bend=.02, sides=4, seg=1, fine=True)
def frond(p, d, L=1.6, tint=(.62, .86, .42), out=(0, 1, 0), w=.5, droop=.25, n=3):      # a cut palm branch thrown on for cover: a rib with leaflets fanned down both sides
    p, d, o = A(p, float), norm(A(d, float)), A(out, float); s = norm(np.cross(o, d)); tt = A(tint) * rr(.7, 1.15)
    for i in range(n):
        for sg in (-1, 1): t = (i + .15) / n; strip(p + d * L * t * .75, d * (.62 + .5 * t) + s * sg * .8, norm(d - s * sg), norm(o + s * sg * .2), w * (1.15 - .35 * t), L / n * 1.15, PALM, tt * rr(.88, 1.12), (.015, .06, .02), droop=droop, cols=1, v=(.42, 1.), fine=sg > 0, wide=.62)
def tuft(p, h=.42, tint=(.62, .72, .30), n=4, fine=True):      # weeds, stood on their heads out of the straw tile, leaning every way
    for i in range(n): a = i / n * 6.28 + rr(-.5, .5); d = A((math.cos(a), 0, math.sin(a))); strip(A(p, float) - (0, .04, 0) + d * .03, d * rr(.25, .7) + (0, 1, 0), np.cross(d, (0, 1, 0)), d, h * rr(.7, 1.25), rr(.16, .30), FRINGE, A(tint) * rr(.6, 1.1), (0, .02, .10), cols=1, v=(.72, .995), fine=fine, wide=.7)

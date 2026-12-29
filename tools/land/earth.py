"""python3 earth.py TEXDIR [--look OUT.png]    bakes tex/gr_mud_* and tex/gr_dirt_*: 7 m of wet mud and 6.5 m of trodden red earth, wrapping round

Seen from above. As in rock.py one height map comes first (ruts, footprints, crusts, clods, stones) and the colour, tilt and shade follow from it.
_c is colour. _n holds the tilt in red and green and the shade between the lumps in blue; js/land.js moves that shade into the colour's alpha.
The average colours are held to what the rest of the ground was tuned for (WANT). The other three layers, grass, litter and rice, came from a baker that is lost.
"""
import sys, os, numpy as np
from PIL import Image, ImageDraw
from tile import *
N = 1024
WANT = dict(mud=(101.8, 85.4, 65.3), dirt=(123.4, 91.1, 66.2)) # mean of the picture, 0 to 255

def crust(nx, seed, wob, width):
    """mud that has dried and split: plates with raised, curling rims and a gap between"""
    a, b = (noise(N, nx * 1.4, nx * 1.4, seed + 1, 4) - .5) * wob, (noise(N, nx * 1.4, nx * 1.4, seed + 2, 4) - .5) * wob; I, e, _, _ = cells(N, nx, nx, seed, a, b); return I, e, np.exp(-(e / width) ** 2)
def stamp(out, x, y, ang, L, W, f):
    """press a shape into the ground at x, y (metres to texels done by the caller), turned to ang"""
    R = int(max(L, W) * 1.6) + 2; j, i = np.mgrid[-R:R + 1, -R:R + 1]; c, s = np.cos(ang), np.sin(ang); u, v = (i * c + j * s) / L, (-i * s + j * c) / W; out[np.ix_((j[:, 0] + int(y)) % N, (i[0] + int(x)) % N)] += f(u, v)
def sandal(u, v): # a flat sandal: long oval, heel and ball deeper, a rim of squeezed-up earth round it
    w = 1 + .22 * np.clip(u, -1, 1) - .30 * np.exp(-((u + .15) / .3) ** 2); d = np.hypot(u, v / w); return -smooth(1.05, .82, d) * (.75 + .35 * np.exp(-((u - .5) ** 2 + (v / .8) ** 2) / .14) + .3 * np.exp(-((u + .65) ** 2 + v * v) / .1)) + .42 * np.exp(-((d - 1.18) / .16) ** 2)
def hoof(u, v): # a buffalo: two halves with a ridge between
    d = np.hypot(u, v); return -smooth(1.02, .75, d) * (1.15 - .95 * np.exp(-(v / .16) ** 2)) + .55 * np.exp(-((d - 1.22) / .2) ** 2)
def path(h, r, M, n, hoofs, deep):
    """lines of prints that cross the tile and come back in on the other side"""
    for _ in range(n):
        x, y = r.random(2) * N; a = r.uniform(0, 6.28); step = (.42 if not hoofs else .34) * M; side = 1
        for i in range(r.integers(6, 13)): a += r.normal(0, .10); x += np.cos(a) * step; y += np.sin(a) * step; side = -side; o = (.09 if not hoofs else .16) * M * side; k = deep * r.uniform(.5, 1.1); f = hoof if hoofs else sandal; L, W = (.125, .05) if not hoofs else (.085, .085); stamp(h, x - np.sin(a) * o, y + np.cos(a) * o, a + r.normal(0, .15), L * M, W * M, lambda u, v: f(u, v) * k)
def bits(r, n, M, lo, hi, wide, cols, mask):
    """straw, twigs and leaf scraps, drawn at double size: colour, cover and height"""
    S = 2; im = Image.new('RGBA', (N * S, N * S)); d = ImageDraw.Draw(im); 
    for _ in range(n):
        x, y = r.random(2) * N
        if r.random() > mask[int(y), int(x)]: continue
        a = r.uniform(0, 3.14); L = r.uniform(lo, hi) * M * S; b = r.normal(0, .35); q = [(x * S + np.cos(a + b * t) * L * (t - .5), y * S + np.sin(a + b * t) * L * (t - .5)) for t in (0, .33, .66, 1)]; k = r.uniform(.6, 1.25); c = tuple(int(np.clip(v * k, 0, 255)) for v in cols[r.integers(len(cols))]) + (255,); w = max(1, round(wide * M * S * r.uniform(.6, 1.4)))
        for ox in (-N * S, 0, N * S):
            for oy in (-N * S, 0, N * S):
                if -L < x * S + ox < N * S + L and -L < y * S + oy < N * S + L: d.line([(p + ox, t + oy) for p, t in q], fill=c, width=w)
    a = half(np.asarray(im).astype(float) / 255); al = a[..., 3]; return lin(a[..., :3] / np.maximum(al, .02)[..., None]), al
def pebbles(r, nx, seed, keep, wob=.0):
    I, e, px, py = cells(N, nx, nx, seed, (noise(N, nx * 2, nx * 2, seed + 3, 2) - .5) * wob, 0, .8); q = np.random.default_rng(seed + 9); m = nx * nx; on, size, tone = q.random(m) < keep, q.uniform(.16, .40, m), q.uniform(-1, 1, m); d = np.hypot(px, py * q.uniform(.8, 1.3, m)[I]) / size[I]; h = np.sqrt(np.clip(1 - d * d, 0, 1)) * on[I]; return h, smooth(1.0, .86, d) * on[I], tone[I], size[I]

def mud():
    T = 7.; M = N / T; r = rng(301); tx = 1 / M; big = noise(N, 4, 4, 1, 6, .5); wetl = smooth(.58, .22, big) # hollows hold water and stay smooth and dark
    dry = smooth(.45, .95, big) * (.45 + .55 * smooth(.35, .65, noise(N, 9, 9, 2, 4))); I, e, gap = crust(34, 11, 14, .10); I2, e2, gap2 = crust(80, 12, 8, .13); q = rng(13).uniform(-1, 1, 34 * 34)[I]
    clod = noise(N, 70, 70, 21, 5, .62); lump = noise(N, 24, 24, 22, 4, .55)
    H = (big - .5) * .10 + (lump - .5) * .040 * (1 - wetl * .7) + (clod - .5) * .016 * (1 - wetl * .7) + dry * (q * .005 + .007 * smooth(.0, .32, e) - .016 * gap - .004 * gap2)
    P = np.zeros((N, N)); path(P, r, M, 8, False, .026); path(P, r, M, 5, True, .032); P = warp(P, (clod - .5) * 9, (lump - .5) * 7); H += P * (.55 + .45 * (1 - dry)); ph, pm, pt, _ = pebbles(r, 60, 31, .06, 8); H += ph * .022
    sc, sa = bits(r, 1500, M, .05, .24, .006, [(150, 128, 78), (112, 92, 56), (74, 62, 42), (168, 150, 100)], .15 + .85 * smooth(.4, .75, noise(N, 6, 6, 41))); H += sa * .008
    ao = hollow(H, tx, (.015, .04, .10)); rim = np.exp(-((big - .335) / .022) ** 2); tone = noise(N, 10, 10, 51, 6, .62)
    c = mix(lin([.36, .30, .235]), lin([.52, .445, .35]), smooth(.2, .85, tone * .5 + dry * .5)); c = mix(c, lin([.60, .53, .43]), dry * smooth(.10, .5, e) * .30 + rim * .12); c = mix(c, lin([.235, .195, .15]), wetl * .62); c = mix(c, lin([.30, .315, .19]), smooth(.80, .97, noise(N, 14, 14, 52)) * wetl * .35)
    c *= (1 + (clod - .5) * .42 + q * .08 * dry)[..., None]; c = mix(c, lin([.43, .40, .36]) * (1 + pt * .35)[..., None], pm * .85); c = mix(c, sc, sa * .85)
    return H, tx, ao, c, .85
def dirt():
    T = 6.5; M = N / T; r = rng(302); tx = 1 / M; big = noise(N, 3, 3, 101, 6, .5); clod = noise(N, 80, 80, 121, 5, .64); lump = noise(N, 26, 26, 122, 4, .55); y, x = np.mgrid[:N, :N]
    hard = .52 + .48 * smooth(.15, .75, big); I, e, gap = crust(22, 111, 26, .055); gap *= smooth(.45, .75, noise(N, 5, 5, 112)) * hard # trodden hard in places and only cracked there, crumbs in the rest
    H = (big - .5) * .07 + (lump - .5) * .030 * (1.2 - hard) + (clod - .5) * .013 * (1.25 - hard) + (noise(N, 9, 9, 123, 5, .6) - .5) * .022 - gap * .010
    # a cart has been this way: two wheel ruts wandering across, with grit thrown up along the edge
    rut = np.zeros((N, N)); wob = (warp(noise(N, 2, 2, 131, 2), 0, np.zeros((N, N))) - .5) * .9 * M
    for o in (1.6, 2.95): d = (y + wob - o * M + N / 2) % N - N / 2; d = d / M; rut += -smooth(.085, .045, abs(d)) + .55 * np.exp(-((abs(d) - .125) / .035) ** 2)
    rut *= .35 + .75 * smooth(.25, .7, noise(N, 5, 5, 132)); H += warp(rut, (clod - .5) * 8, (lump - .5) * 9) * .020
    P = np.zeros((N, N)); path(P, r, M, 11, False, .020); path(P, r, M, 3, True, .024); H += warp(P, (clod - .5) * 8, (lump - .5) * 6)
    h1, m1, t1, _ = pebbles(r, 44, 141, .10, 8); h2, m2, t2, _ = pebbles(r, 120, 142, .22 , 4); loose = smooth(.60, .30, hard); H += h1 * .034 + h2 * .011 * (.3 + loose)
    sc, sa = bits(r, 1700, M, .04, .20, .005, [(172, 146, 92), (128, 100, 62), (86, 66, 44), (110, 104, 58)], .10 + .9 * smooth(.45, .8, noise(N, 5, 5, 143))); H += sa * .007
    ao = hollow(H, tx, (.015, .04, .10)); tone = noise(N, 9, 9, 151, 6, .62)
    c = mix(lin([.45, .315, .215]), lin([.575, .425, .305]), smooth(.2, .85, tone * .6 + hard * .4)); c = mix(c, lin([.665, .525, .395]), smooth(.62, .95, noise(N, 16, 16, 152) * .5 + hard * .5) * .55); c = mix(c, lin([.36, .245, .17]), smooth(.45, .95, noise(N, 7, 7, 153)) * .32)
    c *= (1 + (clod - .5) * .10)[..., None]; c = mix(c, lin([.50, .43, .37]) * (1 + t1 * .4)[..., None], m1 * .85); c = mix(c, lin([.55, .42, .32]) * (1 + t2 * .45)[..., None], m2 * .6); c = mix(c, sc, sa * .85)
    return H, tx, ao, c, .5 # trodden earth is close to flat

if __name__ == '__main__':
    out, show = sys.argv[1], []
    for k, f in (('mud', mud), ('dirt', dirt)):
        H, tx, ao, c, tilt = f(); nx, ny = slope(H, tx); c = c * (np.clip(ao, 0, 1.1) ** (.45 if k == 'mud' else .25))[..., None] # the game shades the hollows again, so only half of it goes in here
        for _ in range(4): c *= lin(np.array(WANT[k]) / 255) / lin(srgb(c).mean((0, 1))) # hold the average
        C = half(srgb(c)); K = packn(half(nx) * tilt, half(ny) * tilt, half(smooth(.05, 1.15, ao)))
        for a, t, q in ((C, 'c', 82), (K, 'n', 84)): p = f'{out}/gr_{k}_{t}.webp'; Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(p, quality=q, method=6); print(p, os.path.getsize(p), (a.mean((0, 1)) * 255).round(1), 'spread', (a.std((0, 1)) * 255).round(1))
        n = np.dstack([half(nx), half(ny), np.ones((N // 2, N // 2))]); n /= np.linalg.norm(n, axis=2, keepdims=True); show.append(srgb(lin(C) * (np.clip(n @ np.array([-.6, .45, .66]), 0, 1) * 1.5 + .3)[..., None]))
    if '--look' in sys.argv: s = np.hstack(show); Image.fromarray((np.vstack([s, s]) * 255).astype(np.uint8)).save(sys.argv[sys.argv.index('--look') + 1])

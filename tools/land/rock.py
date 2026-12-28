"""python3 rock.py TEXDIR [--look OUT.png]    bakes tex/gr_rock_c.webp and tex/gr_rock_n.webp: 150 m of weathered limestone cliff that wraps round

Seen from the side, up is up. It is one height map (slabs, beds, cracks, flutes, caves) and everything else follows from that: the tilt, the shade in the hollows,
the black water stains that run down from the ledges, the rust under the overhangs and the pale scars where a slab has come away.
_c is colour. _n holds the tilt in red and green, and in blue where a plant could get a hold (ledges and cracks).
"""
import sys, os, numpy as np
from PIL import Image
from tile import *
N, T = int(os.environ.get('SIZE', 2048)), 150.; tx = T / N; M = 1 / tx  # M: texels in a metre
yy, xx = np.mgrid[:N, :N].astype(float)

# ---------- shape, in metres out from the face ----------
wx = (noise(N, 5, 4, 1) - .5) * 9 * M; wy = (noise(N, 4, 6, 2) - .5) * 10 * M; fx = (noise(N, 34, 26, 3) - .5) * 1.7 * M; fy = (noise(N, 30, 34, 4) - .5) * 1.5 * M
def slabs(nx, ny, seed, out, tilt, k=1.):
    I, e, px, py = cells(N, nx, ny, seed, wx * k + fx * 1.2, wy * k + fy * 1.2); r = rng(seed + 50); m = nx * ny; o, a, b = r.uniform(-1, 1, m), r.uniform(-1, 1, m), r.uniform(-1, 1, m)
    return I, e, o[I], o[I] * out + (a[I] * px + b[I] * py) * tilt
I1, e1, o1, s1 = slabs(9, 5, 11, 1.7, 1.5); I2, e2, o2, s2 = slabs(26, 13, 12, .62, .75); I3, e3, o3, s3 = slabs(64, 40, 13, .20, .26, .6)
# beds: level courses of different thickness. Each stands a little in or out, with a worn notch between two of them
r = rng(5); edges = np.cumsum(r.uniform(.35, 1.5, 17)); edges = np.r_[0, edges[:-1]] / edges[-1] * N; edges = edges.astype(int); prof = np.zeros(N); gap = np.zeros(N); lip = np.zeros(N); off = r.uniform(-1, 1, len(edges)); deep = r.uniform(.25, 1, len(edges))
y1 = np.arange(N) + .5
for i, e in enumerate(edges):
    f = edges[(i + 1) % len(edges)] or N; m = (y1 >= e) & (y1 < f); t = (y1 - e) / (f - e); prof[m] = off[i] * .75 - .55 * t[m] ** 2 # each course leans in towards its foot, so the next one down makes a ledge
    d = np.minimum(abs(y1 - e), N - abs(y1 - e)) / M; gap = np.maximum(gap, deep[i] * np.exp(-(d / .55) ** 2))
by = (yy + wy * .55 + fy * .8 + (noise(N, 2, 2, 6) - .5) * 5 * M) % N; bed = np.interp(by, y1, prof, period=N); notch = np.interp(by, y1, gap, period=N); have = smooth(.22, .62, noise(N, 5, 4, 7)); bed *= have; notch = notch * have
# flutes: rain has cut round gutters down the face with sharp ribs between. They fade in and out, and start again below each big ledge
def flute(w, seed, bend):
    q = noise(N, T / w, T / w / 11, seed, 3, .42); q = warp(q, wx * bend + fx * .35, np.zeros_like(q)); return 1 - abs(q * 2 - 1)
fl = flute(5.2, 21, .35) * 1.15 + flute(2.3, 22, .3) * .5; fm = smooth(.28, .66, noise(N, 6, 4, 23)); fl = (fl - fl.mean()) * (.30 + .95 * fm)
# caves and rotten holes, mostly on the bed lines
cv = noise(N, 12, 19, 31, 2); cave = smooth(.972, .994, cv + notch * .03 + (noise(N, 60, 60, 32) - .5) * .03 + (noise(N, 4, 3, 33) - .75) * .06)
crack = np.exp(-(e1 / .035) ** 2) * .9 + np.exp(-(e2 / .05) ** 2) * .38 + np.exp(-(e3 / .06) ** 2) * .10
rough = (noise(N, 40, 40, 41, 6, .62) - .5) * .55 + (noise(N, 170, 120, 42, 4, .7) - .5) * .20
H = s1 + s2 * .9 + s3 + bed * 1.5 - notch * 1.15 + fl * 1.0 - crack * .9 - cave * 3.2 + rough + (noise(N, 4, 3, 43, 3) - .5) * 3.0

# ---------- what follows from the shape ----------
nx, ny = slope(H, tx); hs = blur(H, .45 * M); _, up = slope(hs, tx); ao = hollow(H, tx, (.5, 1.5, 4., 9.))
ledge = np.clip(up, 0, 3) * smooth(.15, .8, up); under = smooth(.12, .9, -slope(blur(H, .9 * M), tx)[1])
hold = np.clip(blur(ledge, .7 * M) * .62 + crack * .22 + notch * .28 * smooth(.3, .6, noise(N, 24, 10, 51)), 0, 1.4)
# plants do not sit in even lines: some stretches are bare
hold = hold * (.35 + .95 * smooth(.30, .62, noise(N, 9, 8, 52))) + (noise(N, 60, 55, 53, 3) - .5) * .30
def run(src, keep, wob, seed):
    """let a stain run down the face: each row is the one above it, a little fainter, plus whatever starts here"""
    a = np.zeros(N); out = np.zeros((N, N)); w = np.round(np.cumsum((rng(seed).random(2 * N) - .5) * wob)).astype(int); k = .5 ** (1 / (keep * M))
    for y in range(2 * N): a = np.maximum(np.roll(a, w[y] - w[y - 1] if y else 0) * k, src[y % N]); out[y % N] = a
    return out
thin = noise(N, 62, 3, 61, 4, .7); drip = run(smooth(.10, .75, blur(ledge, .5 * M) + notch * .7) * smooth(.52, .80, noise(N, 36, 14, 62)), 26, .5, 63) # half gone after 26 m
black = np.clip(drip * (.35 + 1.1 * thin) * 1.25, 0, 1) * smooth(.20, .55, noise(N, 6, 3, 64)); black = np.maximum(black, smooth(.66, .92, noise(N, 34, 2.6, 65, 4, .6)) * smooth(.40, .70, noise(N, 7, 3, 66)) * .85)
black = np.maximum(black, smooth(.60, .80, noise(N, 9, 1.6, 73, 5, .55) * .8 + drip * .2 + (thin - .5) * .35) * .9) # broad curtains of it, seen from a long way off
white = run(smooth(.80, .95, noise(N, 48, 20, 67)) * smooth(.2, .7, notch + under * .5), 14, .4, 68) * (.3 + thin)
scar = smooth(.42, .72, -o2 * .55 - o1 * .35 + (noise(N, 9, 7, 71) - .5) * .9); rust = np.clip(under * .75 + scar * .55 + notch * .4, 0, 1) * smooth(.50, .82, noise(N, 11, 7, 72, 5, .6)); rust = np.maximum(rust, smooth(.80, .95, noise(N, 5, 3.5, 74, 6, .6)) * .7)

old = lin([.52, .515, .485]); pale = lin([.735, .705, .63]); cream = lin([.80, .715, .575]); ochre = lin([.69, .525, .345]); iron = lin([.50, .335, .215]); soot = lin([.165, .165, .160]); lime = lin([.83, .82, .78]); moss = lin([.33, .36, .20])
tone = noise(N, 6, 3.2, 81, 6, .6); c = mix(old, pale, smooth(.25, .85, tone * .62 + noise(N, 40, 9, 82) * .38)); c = c * (1 + o2 * .10 + o3 * .10 + (noise(N, 90, 70, 83, 4, .7) - .5) * .34)[..., None]
c = mix(c, cream, scar * .62); c = mix(c, mix(ochre, iron, smooth(.45, .75, noise(N, 26, 18, 84))), rust * .66); c = mix(c, lime, np.clip(white, 0, 1) * .55); c = mix(c, soot, np.clip(black, 0, 1) * .80); c = mix(c, moss, np.clip(hold - .25, 0, 1) * .55)
c *= (np.clip(ao, 0, 1.1) ** 1.25 * (1 - .45 * cave))[..., None]; c *= .90

if __name__ == '__main__':
    out = sys.argv[1]; C = srgb(half(c)); K = packn(blur(half(nx), .7) * .9, blur(half(ny), .7) * .9, blur(half(np.clip(hold, 0, 1)), .7)) # finer than this is never seen and costs a lot to send
    for a, k, q in ((C, 'c', 80), (K, 'n', 74)): f = f'{out}/gr_rock_{k}.webp'; Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(f, quality=q, method=6); print(f, os.path.getsize(f), 'mean', a.mean((0, 1)).round(3))
    if '--look' in sys.argv: # lit from the upper left, twice over so a seam would show
        l = np.array([-.55, .5, .67]); n = np.dstack([half(nx), half(ny), np.ones((N // 2, N // 2))]); n /= np.linalg.norm(n, axis=2, keepdims=True); s = srgb(half(c) * (np.clip(n @ l, 0, 1) * 2.3 + .35)[..., None]); Image.fromarray((np.hstack([np.tile(s, (1, 2, 1))[:, :N * 3 // 4], np.dstack([half(np.clip(hold, 0, 1))] * 3)]) * 255).astype(np.uint8)).save(sys.argv[sys.argv.index('--look') + 1])

# The surfaces of the cabin, as tiles that repeat without a seam: tex/cb_NAME_c.webp (colour) and tex/cb_NAME_n.webp (slope x, slope y, roughness).
# Colours are kept close to white so that the model's own tint decides the paint. Run: python3 tiles.py ../../tex [preview.png]
import numpy as np, sys
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
N = 1024; Y, X = np.mgrid[0:N, 0:N] / N
srgb = lambda x: np.where(x <= .0031308, 12.92 * x, 1.055 * np.clip(x, 1e-6, None) ** (1 / 2.4) - .055)
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
blur = lambda a, s: gaussian_filter(a, s, mode='wrap')

def noise(seed, lo, hi, p=1.0, ax=1.0, ay=1.0):
    """periodic noise from a band of frequencies (cycles per tile), scaled to 0..1 by rank so any threshold is a share of the area"""
    r = np.random.default_rng(seed); f = np.fft.fftfreq(N) * N; fx, fy = np.meshgrid(f * ax, f * ay); k = np.hypot(fx, fy)
    A = np.where((k >= lo) & (k <= hi), 1 / np.maximum(k, 1) ** p, 0); h = np.fft.ifft2(np.fft.fft2(r.standard_normal((N, N))) * A).real
    o = h.ravel().argsort().argsort().reshape(N, N) / (N * N - 1); return o

def lines(seed, n, lmin, lmax, wid, ang=None, spread=6.3, bend=.15):
    """scratches: thin lines that wrap round the edges"""
    from PIL import ImageDraw
    r = np.random.default_rng(seed); im = Image.new('F', (N, N)); d = ImageDraw.Draw(im)
    for _ in range(n):
        x, y = r.random(2) * N; a = (r.random() * 6.283 if ang is None else ang + r.normal() * spread); L = r.uniform(lmin, lmax) * N; v = r.uniform(.25, 1); b = r.normal() * bend; P = []
        for i in range(12): P.append((x, y)); a += b / 12; x += np.cos(a) * L / 12; y += np.sin(a) * L / 12
        for ox in (-N, 0, N):
            for oy in (-N, 0, N): d.line([(p[0] + ox, p[1] + oy) for p in P], fill=float(v), width=int(r.integers(1, wid + 1)))
    return np.asarray(im)

def out(name, c, h, rough, depth, size=N):
    """h is height in the same unit as the tile is wide, times depth"""
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * N / 2 * depth; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * N / 2 * depth; l = np.sqrt(gx ** 2 + gy ** 2 + 1)
    c = np.clip(c, 0, 1); n = np.stack([.5 - .5 * gx / l, .5 + .5 * gy / l, np.clip(rough, 0, 1)], -1)
    im = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).resize((size, size), Image.LANCZOS)
    C, M = im(srgb(c)), im(n); C.save(f'{D}/cb_{name}_c.webp', quality=80, method=6); M.save(f'{D}/cb_{name}_n.webp', quality=82, method=6); shots.append((name, C, M))
g3 = lambda v, t=(1, 1, 1): np.stack([v * k for k in t], -1)
mix = lambda a, b, m: a * (1 - m[..., None]) + b * m[..., None]
D = sys.argv[1]; shots = []

# ---- paint: a sprayed interior coat, worn matt by hands and boots. One tile is 0.8 m
big, mid, fine, grit = noise(1, 1, 7, 1.2), noise(2, 5, 40, 1), noise(3, 60, 300, .4), noise(4, 200, 512, 0)
scr = np.clip(lines(5, 420, .02, .16, 1), 0, 1); deep = np.clip(lines(6, 46, .03, .22, 2), 0, 1); run = noise(7, 3, 90, .6, 1, .06)
v = .80 + .16 * (big - .5) + .13 * (mid - .5) + .05 * (fine - .5); v *= 1 - .22 * step(.62, 1, run) * step(.3, .8, big); v += .07 * scr
c = g3(v); c = mix(c, g3(v * .62, (1.05, .94, .78)), .55 * step(.66, .98, mid * .55 + big * .45)); chip = np.clip(deep + step(.985, .995, noise(8, 14, 130, .7)), 0, 1); c = mix(c, g3(.60 + .2 * fine, (1, 1, .98)), .75 * chip)
out('paint', c, .0012 * blur(grit, 1.2) + .0010 * blur(mid, 3) - .0011 * blur(chip, .8), .50 + .22 * (mid - .5) + .10 * (fine - .5) - .10 * scr - .12 * chip, 1.0)

# ---- quilt: sound blanket, stitched in squares with the fill pushing up between. Six squares, 0.54 m
q = 6; wob = lambda s: (noise(s, 2, 9, 1) - .5) * .010; U, V = (X + wob(11)) * q, (Y + wob(12)) * q; fu, fv = np.abs(U % 1 - .5) * 2, np.abs(V % 1 - .5) * 2
iu, iv = np.floor(U).astype(int) % q, np.floor(V).astype(int) % q; r = np.random.default_rng(13); fat = r.uniform(.72, 1.12, (q, q))[iv, iu]; wear_ = r.uniform(.90, 1.07, (q, q))[iv, iu]
pil = ((1 - fu ** 2.2) * (1 - fv ** 2.2)) ** .66 * fat; edge = np.maximum(fu, fv)
ruck = np.zeros((N, N))      # little puckers pulled in by the thread, square to each seam
for a, b, s in ((fu, V, 14), (fv, U, 15)): t = noise(s, 30, 110, .3); ruck += np.sin(b * 6.283 * 7 + t * 9) * np.exp(-((1 - a) / .17) ** 2)
sag = blur(noise(16, 4, 26, 1.1) - .5, 2); w1 = np.sin(X * 6.283 * 190) * .5 + .5; w2 = np.sin(Y * 6.283 * 190) * .5 + .5; weave = w1 * w2
stit = np.zeros((N, N))
for a, b in ((fu, V), (fv, U)): stit = np.maximum(stit, step(.972, .990, a) * step(-.2, .3, np.sin(b * 6.283 * 9)))
h = .016 * pil + .0011 * ruck * (.4 + pil) + .0060 * sag * pil + .00022 * weave - .0016 * step(.95, 1, edge)
ao = np.clip(.40 + .60 * step(0, .75, pil), 0, 1); grime = step(.45, .95, noise(17, 1, 9, 1.1) * .6 + noise(18, 8, 60, .9) * .4)
v = (.80 + .10 * (noise(19, 40, 300, .5) - .5) + .12 * sag + .05 * (weave - .3)) * ao * wear_; v *= 1 - .22 * grime; c = g3(v, (1, 1, .985)); c = mix(c, g3(v * .8, (1.08, .95, .78)), .45 * grime); c = mix(c, g3(.70 * np.ones_like(v), (1, .97, .84)), .7 * stit)
out('quilt', c, h * .55 + .0009 * blur(stit, .7), .80 + .10 * (1 - ao) - .16 * step(.8, 1, pil) * (.5 + .5 * grime) + .04 * (weave - .5), 1.0)

# ---- floor: ribbed non-skid deck, walked down to metal, with red mud tracked in. One tile is 1.0 m
grain = noise(21, 150, 420, .1); coat = .60 + .20 * (noise(22, 2, 14, 1.1) - .5) + .20 * (grain - .5); worn = step(.52, .80, noise(23, 2, 12, 1.3) * .55 + noise(24, 14, 160, .8) * .45); hs = np.clip(lines(25, 520, .03, .30, 1, 0, .5), 0, 1); hd = np.clip(lines(26, 60, .04, .30, 2, 0, .9), 0, 1)
c = g3(coat); c = mix(c, g3(.98 + .25 * (grain - .5) + .15 * hs, (.98, 1, 1.02)), worn * .78); c = mix(c, g3(1.0 + 0 * coat), np.clip(.35 * hs * (.3 + worn) + .7 * hd, 0, 1) * .7)
mud = step(.66, 1.02, noise(27, 2, 18, 1.2) * .6 + noise(28, 20, 200, .7) * .4)
tread = np.zeros((N, N))   # a few boot prints: lugged sole and heel
for k in range(7):
    r = np.random.default_rng(300 + k); cx, cy, a = r.random(), r.random(), r.normal() * .7 + (3.14 if r.random() < .5 else 0); dx, dy = (X - cx + .5) % 1 - .5, (Y - cy + .5) % 1 - .5; u, w = dx * np.cos(a) + dy * np.sin(a), -dx * np.sin(a) + dy * np.cos(a)
    sole = step(1, .93, np.hypot((u - .045) / .088, w / (.047 - .06 * np.clip(-(u - .04), 0, .05)))) ; heel = step(1, .92, np.hypot((u + .092) / .036, w / .036)); lug = step(-.1, .25, np.sin(u * 6.283 / .021 + np.sign(w) * 1.0 + w * 26)) * step(.0025, .0045, np.abs(w)); tread = np.maximum(tread, np.maximum(sole, heel) * lug * r.uniform(.45, .95) * step(.12, .5, noise(320 + k, 12, 90, .7)))
c = mix(c, g3(.42 + .22 * noise(29, 20, 260, .6), (1.18, .80, .54)), np.clip(mud * .62, 0, 1)); c = mix(c, g3(.50 + .1 * grain, (1.18, .82, .58)), tread * .72)
out('floor', c, .0013 * blur(grain, .9) * (1 - .7 * worn) + .0016 * blur(mud, 1.5) * noise(30, 40, 260, .4) + .0010 * blur(tread, 1) - .0009 * hd, .72 - .28 * worn + .22 * mud - .08 * hs + .10 * tread, 1.0)

# ---- canvas and webbing, 0.25 m
n = 72; a, b = np.sin(X * 6.283 * n), np.sin(Y * 6.283 * n); over = (np.floor(X * n) + np.floor(Y * n)) % 2; th = np.where(over > 0, np.abs(np.sin(X * 3.1416 * n)), np.abs(np.sin(Y * 3.1416 * n))); slub = noise(41, 2, 120, .5, 1, .12) * .5 + noise(42, 2, 120, .5, .12, 1) * .5
v = (.62 + .30 * th) * (.88 + .30 * (slub - .5)) * (.92 + .22 * (noise(43, 1, 9, 1.2) - .5)); c = g3(v); c = mix(c, g3(v * .72, (1.10, .95, .74)), .6 * step(.6, .95, noise(44, 2, 24, 1.1)))
out('canvas', c, .0011 * th + .0016 * (slub - .5) + .012 * blur(noise(45, 2, 12, 1.4) - .5, 5), .90 - .06 * th, 1.0, 512)

# ---- black crackle and rubber, 0.2 m
w = noise(51, 60, 170, .4); cr = 1 - np.abs(w - .5) * 2; v = .62 + .25 * cr * (noise(52, 4, 40, .8)) ; dust = step(.55, 1, noise(53, 1, 20, 1)); c = mix(g3(v), g3(np.full((N, N), .95), (1.1, .98, .80)), dust * .30)
out('crackle', c, .0024 * blur(cr, 1.5), .58 + .18 * dust - .14 * cr, 1.0, 512)

# ---- bare aluminium and steel, 0.5 m, brushed along x
br = noise(61, 4, 480, .25, .03, 1); sc = np.clip(lines(63, 700, .02, .16, 1, 0, .25), 0, 1); nick = np.clip(lines(67, 1100, .003, .014, 2), 0, 1); v = .80 + .16 * (br - .5) + .07 * (noise(62, 1, 12, 1.1) - .5) + .17 * sc - .24 * nick     # scratched and nicked rather than blotched
ox = step(.74, .92, noise(64, 24, 120, .6)) * step(.45, .85, noise(68, 2, 14, 1)); c = mix(g3(v), g3(v * .55, (1.05, .96, .84)), ox * .5)
out('metal', c, .0007 * br + .0006 * blur(noise(65, 3, 30, 1), 3) - .0005 * blur(nick, .8), .34 + .12 * (noise(66, 3, 60, .8) - .5) + .24 * ox - .12 * sc + .14 * nick, 1.0, 512)

# ---- oiled walnut, 0.3 m, grain along x
wp = (noise(71, 1, 5, 1.4) - .5) * .06; gr = np.sin((Y + wp + .02 * np.sin(X * 6.283)) * 6.283 * 16 + noise(72, 1, 12, 1.2, .2, 1) * 7) * .5 + .5; por = step(.80, .97, noise(73, 20, 420, .2, .05, 1)); v = .55 + .30 * gr + .14 * (noise(74, 8, 200, .5, .1, 1) - .5); c = g3(v, (1, .92, .86)); c = mix(c, g3(v * .45), por * .6); c = mix(c, g3(v * .5), np.clip(lines(75, 40, .02, .12, 2), 0, 1) * .5)
out('wood', c, -.0006 * por + .0005 * gr, .44 + .16 * por + .10 * (noise(76, 2, 20, 1) - .5), 1.0, 512)

# ---- cardboard and paper, 0.4 m
fl = np.sin(X * 6.283 * 70) * .5 + .5; v = .82 + .05 * (fl - .5) + .10 * (noise(81, 30, 400, .3) - .5) + .10 * (noise(82, 1, 14, 1.1) - .5); st = step(.72, .92, noise(83, 1, 16, 1.2)); c = mix(g3(v, (1, .97, .92)), g3(v * .70, (1.02, .90, .74)), st * .6)
out('card', c, .0005 * fl + .0016 * blur(noise(84, 3, 20, 1.2), 4), .90 - .10 * st, 1.0, 512)

if len(sys.argv) > 2:
    S = Image.new('RGB', (380 * len(shots), 760))
    for i, (n, c, m) in enumerate(shots): S.paste(c.resize((376, 376)), (i * 380, 0)); S.paste(m.resize((376, 376)), (i * 380, 380))
    S.save(sys.argv[2])

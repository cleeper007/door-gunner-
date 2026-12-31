"""Draws the briefing map from the same baked terrain the game flies over, in the style of a 1960s Army Map Service sheet.
python3 tools/ui/map.py  -> img/map.webp, and with LETTER=1.8 img/map_s.webp for phones   (needs numpy, scipy, matplotlib, scikit-image, pillow)    1 sheet = 500 x 500 m, north (-z) up"""
import os, io, numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import gaussian_filter as blur, zoom, label, binary_opening
from skimage.morphology import skeletonize
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.patches import Polygon
from matplotlib import font_manager
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'); N, S, PX = 1024, 512, 1600; K = float(os.environ.get('LETTER', 1)); OUT = 'map' if K == 1 else 'map_s'
im = lambda n: np.asarray(Image.open(f'{R}/tex/{n}.webp').convert('RGB')).astype(float)
h, f = im('land_h'), im('land_f'); H = (h[..., 0] * 256 + h[..., 1]) / 65535 * 80 - 8; J = h[..., 2] / 255; ED = f[..., 0] / 255 * 4; PL = f[..., 1]; DI = f[..., 2] / 255
ax_ = (np.arange(N) + .5) / N * S - S / 2; X, Z = np.meshgrid(ax_, ax_)
# the town: the ground js/land.js levels for it, and its houses read out of js/camp.js
import re, json; TX, TZ, TA = -118, 34, .05; _c, _s = np.cos(TA), np.sin(TA); _in = (np.abs((X - TX) * _c + (Z - TZ) * _s) < 55) & (np.abs((Z - TZ) * _c - (X - TX) * _s) < 47); _lab = np.zeros(PL.shape, int); _k = 0
for v in np.unique(PL[PL >= 30]): q, m = label(PL == v); _lab[q > 0] = q[q > 0] + _k; _k += m
_gone = np.isin(_lab, np.unique(_lab[_in & (_lab > 0)])); PL[_gone] = 0; J[_in] = 0; DI[blur(_in.astype(float), 4) > .3] = 0
src = open(f'{R}/js/camp.js').read(); src = src[src.index("name: 'town'"):]; TOWN = [(k, *map(float, v.split(','))) for k, v in re.findall(r"\['(shop\d?|church|market|house|hut)', ([^\]]+)\]", src[:src.index('stores:')])]
river = lambda z: 46 * np.sin(z * .0095) + 22 * np.sin(z * .021 + 1.3)
camps = [(86, 14, .4), (-72, -20, 2.2), (-26, 152, 4), (18, -168, 1.2)]
PAPER, GREEN, BLUE, SHORE, BROWN, INK, RICE = '#ece8da', '#b9cf9c', '#a9d1de', '#2f7f9e', '#a8703c', '#23211d', '#6fb0c8'
fig = plt.figure(figsize=(16, 16), dpi=PX / 16); a = fig.add_axes([0, 0, 1, 1]); a.set_xlim(-250, 250); a.set_ylim(250, -250); a.axis('off'); fig.patch.set_facecolor(PAPER)
Hs = blur(H, 3.2); pools, _ = label(blur(H, 1) < .35); wet = blur((pools == pools[N // 2, int((river(0) / S + .5) * N)]).astype(float), 1.6); pad = (PL >= 30).astype(float); wood = blur(J * (1 - pad), 5)
a.contourf(X, Z, wood, [.40, 9], colors=[GREEN])
# paddies: thin dikes and rows of the small blue rice mark
a.contourf(X, Z, blur(pad, 1.5), [.5, 9], colors=[PAPER]); dike = skeletonize(binary_opening((pad > 0) & (ED < .55)) | ((pad > 0) & (ED < .3)))
a.contour(X, Z, blur((ED * pad + (1 - pad) * 0), 1.0), [.5], colors=[RICE], linewidths=.9)
tk = [];
for j, z in enumerate(np.arange(-248, 250, 6.5)):
    for x in np.arange(-248 + (j % 2) * 5, 250, 10.):
        i, k = int((x / S + .5) * N), int((z / S + .5) * N)
        if PL[k, i] >= 30 and ED[k, i] > 1.6: tk.append((x, z))
for x, z in tk: a.plot([x - 1.5, x + 1.5], [z, z], color=RICE, lw=1); a.plot([x, x], [z, z - 1.6], color=RICE, lw=1); a.plot([x - .9, x - 1.4], [z, z - 1.2], color=RICE, lw=.8); a.plot([x + .9, x + 1.4], [z, z - 1.2], color=RICE, lw=.8)
# contours, every 2 m, every fifth one heavier and numbered
land = np.ma.masked_where((wet > .4) | (blur(pad, 2) > .4), Hs); top = np.nanmax(Hs); lv = np.arange(2, top, 2)
a.contour(X, Z, land, [l for l in lv if l % 10], colors=[BROWN], linewidths=.75); c = a.contour(X, Z, land, [l for l in lv if l % 10 == 0], colors=[BROWN], linewidths=1.7)
font_manager.fontManager.addfont(font_manager.findfont('DejaVu Sans')); a.clabel(c, fmt='%d', fontsize=10, inline_spacing=2, colors=BROWN)
a.contourf(X, Z, wet, [.5, 9], colors=[BLUE]); a.contour(X, Z, wet, [.5], colors=[SHORE], linewidths=1.6)
# trails: the worn dirt, thinned to a dashed line
sk = skeletonize(blur(DI, 1.5) > .34) & (wet < .45); seen = set(); pts = {tuple(p) for p in np.argwhere(sk)}
def walk(p):
    out = [p]; pts.discard(p)
    while True:
        y, x = out[-1]; nx = [(y + dy, x + dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (y + dy, x + dx) in pts]
        if not nx: return out
        pts.discard(nx[0]); out.append(nx[0])
while pts:
    s = next((p for p in pts if sum((p[0] + dy, p[1] + dx) in pts for dy in (-1, 0, 1) for dx in (-1, 0, 1)) <= 2), next(iter(pts))); w = np.array(walk(s))
    if len(w) > 26: g = lambda v: blur(v.astype(float), 3, mode='nearest') / N * S - S / 2; a.plot(g(w[:, 1]), g(w[:, 0]), color=INK, lw=1.5, dashes=(5, 2.6), solid_capstyle='butt')
# hamlets and the bridge
def at(c, dx, dz): ca, sa = np.cos(c[2]), np.sin(c[2]); return c[0] + dx * ca - dz * sa, c[1] + dx * sa + dz * ca
for n, c in enumerate(camps):
    v = -1 if n % 2 else 1
    for dx, dz, t, w, d in [(-9.5, -8.5, .35, 3.1, 2.3), (9.5, -7.5, -.6, 3, 2.2), (-11, 7.5, 1.75, 3, 2.2), (9 * v, 8.5, 2.9 + v * .3, 3.6, 1.8)]:
        q = c[2] - t; x, z = at(c, dx, dz); a.add_patch(Polygon([(x + p * w * np.cos(q) - r * d * np.sin(q), z + p * w * np.sin(q) + r * d * np.cos(q)) for p, r in ((-1, -1), (1, -1), (1, 1), (-1, 1))], fc=INK, ec='none'))
tw = lambda dx, dz: at((TX, TZ, TA), dx, dz)
for p in ([(-50, 0), (52, 0)], [(0, 0), (0, -31)], [(-47, 19.4), (47, 19.4)], [(8, -19), (47, -19.4)]): q = np.array([tw(*v) for v in p]); a.plot(q[:, 0], q[:, 1], color=INK, lw=1.5)
for k, dx, dz, *f_ in TOWN:
    f_ = f_[0] if f_ else 0; w, d = {'church': (4.2, 9.5), 'market': (6, 4), 'house': (4, 2.8), 'hut': (3, 2.4)}.get(k, (2.9, 5.0)); x, z = tw(dx, dz); q = TA - f_; a.add_patch(Polygon([(x + p * w * np.cos(q) - r * d * np.sin(q), z + p * w * np.sin(q) + r * d * np.cos(q)) for p, r in ((-1, -1), (1, -1), (1, 1), (-1, 1))], fc=INK, ec='none'))
x, z = tw(0, 26); a.plot([x, x], [z, z - 9], color=INK, lw=2.4); a.plot([x - 2.4, x + 2.4], [z - 6.2, z - 6.2], color=INK, lw=2.4)
bx = river(4); 
for d in (-1.8, 1.8): a.plot([bx - 26, bx + 26], [4 + d, 4 + d], color=INK, lw=1.8)
for sx in (-1, 1):
    for d in (-1, 1): a.plot([bx + sx * 26, bx + sx * 29], [4 + d * 1.8, 4 + d * 4.6], color=INK, lw=1.8)
from fontTools.ttLib import TTFont
t = TTFont(f'{R}/fonts/franklin.woff2'); t.flavor = None; from fontTools.varLib.instancer import instantiateVariableFont as inst; t = inst(t, {'wght': 600}); tmp = '/tmp/franklin_map.ttf'; t.save(tmp); fp = font_manager.FontProperties(fname=tmp)
import matplotlib.patheffects as pe; halo = [pe.withStroke(linewidth=5, foreground=PAPER)]
for (x, z, _), n, off in zip(camps, ('Ap Mot', 'Ap Hai', 'Ap Ba', 'Ap Bon'), ((0, 27), (8, -31), (0, 29), (0, 29))): a.text(x + off[0], z + off[1] * (1 + (K - 1) * .25), n, fontproperties=fp, fontsize=21 * K, color=INK, ha='center', va='center', path_effects=halo)
zz = 78.; sl = np.degrees(np.arctan2(1, (river(zz + 5) - river(zz - 5)) / 10)); a.text(river(zz), zz, 'Song Dua', fontproperties=fp, fontsize=19 * K, color='#1f6681', ha='center', va='center', rotation=-sl if sl < 90 else 180 - sl, style='italic')
a.text(TX, TZ + 58, 'Tan Phu', fontproperties=fp, fontsize=26 * K, color=INK, ha='center', va='center', path_effects=halo)
# grid
for i, g in enumerate(range(-200, 201, 100)):
    a.axvline(g, color=INK, lw=1, alpha=.75); a.axhline(g, color=INK, lw=1, alpha=.75)
    a.text(g + 2.5, -245 + 3 * K, str(41 + i), fontproperties=fp, fontsize=17 * K, color=INK, va='center', path_effects=halo); a.text(-247, g - 5 * K, str(77 - i), fontproperties=fp, fontsize=17 * K, color=INK, va='center', path_effects=halo)
b = io.BytesIO(); fig.savefig(b, facecolor=PAPER); m = np.asarray(Image.open(b).convert('RGB')).astype(float)
# printed on paper that has been folded into a pocket: grain, two creases, ink a little uneven
rng = np.random.default_rng(3); g = rng.normal(0, 1, (PX, PX)); m *= 1 + .010 * blur(g, .8)[..., None] * 2 + .035 * (blur(rng.normal(0, 1, (PX, PX)), 60) * 60 * 2.2)[..., None].clip(-1, 1)
u = np.arange(PX)
for ax, k in ((1, .335), (1, .668), (0, .5)):
    d = u - PX * k + blur(rng.normal(0, 1, PX), 40) * 8; s = -.055 * np.exp(-((d - 5) / 9.) ** 2) + .075 * np.exp(-(d / 1.6) ** 2) + .018 * np.tanh(d / 60) * np.exp(-np.abs(d) / 160); m *= 1 + (s[None, :, None] if ax else s[:, None, None])
o = Image.fromarray(m.clip(0, 255).astype('uint8')); o = o if K == 1 else o.resize((900, 900), Image.LANCZOS); o.save(f'{R}/img/{OUT}.webp', quality=80, method=6); print(os.path.getsize(f'{R}/img/{OUT}.webp'), 'bytes'); o.save(os.environ['PNG']) if 'PNG' in os.environ else None

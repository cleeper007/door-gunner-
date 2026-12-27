"""Draws "Tailboom", the lettering used for every heading and number in the game, after the block letters painted on a Huey's tail boom:
one stroke width, corners cut at 45 degrees, no curves. python3 tools/ui/font.py  -> fonts/tailboom.woff2   (needs fonttools, brotli, shapely)"""
import os
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union
from shapely import affinity
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.t2CharStringPen import T2CharStringPen
H, S, W, C = 700, 138, 452, 88   # cap height, stroke, width, corner cut (measured on the centre line)
h = S / 2; L, R, B, T, M = h, W - h, h, H - h, H / 2
def line(*p, w=S): return LineString(p).buffer(w / 2, cap_style=2, join_style=2, mitre_limit=8)
def cut(p, c=C, closed=False):
    """replace every right angle in a path by a 45 degree cut"""
    q = []; n = len(p)
    for i, (x, y) in enumerate(p):
        if not closed and i in (0, n - 1): q.append((x, y)); continue
        a, b = p[i - 1], p[(i + 1) % n]
        for (u, v) in (a, b):
            d = ((u - x) ** 2 + (v - y) ** 2) ** .5; q.append((x + (u - x) / d * c, y + (v - y) / d * c))
    return q
def path(*p, c=C): return line(*cut(list(p), c))
def ring(l=L, r=R, b=B, t=T, c=C):
    o = lambda k: Polygon(cut([(l - k, b - k), (r + k, b - k), (r + k, t + k), (l - k, t + k)], c + k * .586, True))
    return o(h).difference(o(-h))
def clip(g, w=W): return g.intersection(box(0, 0, w, H))
def slab(p, q, w=S * 1.0):
    """a diagonal whose ends are flat on the top and bottom lines; w is its horizontal width"""
    return Polygon([(p[0] - w / 2, p[1]), (p[0] + w / 2, p[1]), (q[0] + w / 2, q[1]), (q[0] - w / 2, q[1])])
G = {}; U = lambda *g: unary_union(g)
G['A'] = U(path((L, 0), (L, T), (R, T), (R, 0)), line((L, 270), (R, 270)))
G['B'] = U(line((L, 0), (L, H)), path((L, B), (R, B), (R, M + 12), (L, M + 12), c=72), path((L, M + 12), (R - 14, M + 12), (R - 14, T), (L, T), c=72))
G['C'] = path((R, 232), (R, B), (L, B), (L, T), (R, T), (R, H - 232))
G['D'] = U(line((L, 0), (L, H)), path((L, B), (R, B), (R, T), (L, T)))
G['E'] = U(line((L, 0), (L, H)), line((0, B), (W - 28, B)), line((0, T), (W - 28, T)), line((0, M), (W - 84, M)))
G['F'] = U(line((L, 0), (L, H)), line((0, T), (W - 28, T)), line((0, M - 10), (W - 84, M - 10)))
G['G'] = U(path((R, H - 220), (R, T), (L, T), (L, B), (R, B), (R, 372)), line((W / 2 + 6, 372 - h), (W, 372 - h)))
G['H'] = U(line((L, 0), (L, H)), line((R, 0), (R, H)), line((L, M), (R, M)))
G['I'] = line((L, 0), (L, H))
G['J'] = path((R - 40, H), (R - 40, B), (L - 0, B), (L, 236))
G['K'] = clip(U(line((L, 0), (L, H)), slab((R - 2, H), (L + 40, 262), 168), slab((W / 2 - 34, 400), (R - 2, 0), 162)).buffer(0), W + 14)
G['L'] = U(line((L, 0), (L, H)), line((0, B), (W - 40, B)))
G['M'] = U(line((L, 0), (L, H)), line((R + 130, 0), (R + 130, H)), slab((L + 12, H), (W / 2 + 65, 230), 150), slab((R + 118, H), (W / 2 + 65, 230), 150))
G['N'] = U(line((L, 0), (L, H)), line((R + 24, 0), (R + 24, H)), slab((L + 10, H), (R + 14, 0), 158))
G['O'] = ring()
G['P'] = U(line((L, 0), (L, H)), path((L, 284), (R, 284), (R, T), (L, T), c=92))
G['Q'] = U(ring(), clip(slab((W / 2 + 30, 230), (R + 34, 0), 150), W + 34))
G['R'] = U(G['P'], slab((W / 2 + 8, 284), (R + 2, 0), 156))
G['S'] = path((L, 214), (L, B), (R, B), (R, M), (L, M), (L, T), (R, T), (R, H - 214), c=88)
G['T'] = U(line((0, T), (W, T)), line((W / 2, 0), (W / 2, H)))
G['U'] = path((L, H), (L, B), (R, B), (R, H))
G['V'] = U(slab((L + 4, H), (W / 2, 0), 148), slab((R - 4, H), (W / 2, 0), 148))
G['W'] = U(slab((L + 4, H), (190, 0), 142), slab((338, H - 130), (190, 0), 136), slab((338, H - 130), (486, 0), 136), slab((676 - L - 4, H), (486, 0), 142))
G['X'] = U(slab((L + 8, H), (R - 8, 0), 164), slab((R - 8, H), (L + 8, 0), 164))
G['Y'] = U(line((W / 2, 0), (W / 2, 300)), slab((L + 6, H), (W / 2, 250), 150), slab((R - 6, H), (W / 2, 250), 150), box(W / 2 - h, 0, W / 2 + h, 262)).difference(U(Polygon([(0, 250), (W / 2 - h, 250), (W / 2 - h, 330), (0, 330)]).intersection(box(0, 0, W / 2 - h, 262)), Polygon([(W, 250), (W / 2 + h, 250), (W / 2 + h, 262), (W, 262)])))
G['Z'] = U(line((8, T), (W - 8, T)), line((8, B), (W - 8, B)), slab((W - 104, H - S), (104, S), 176))
G['0'] = ring()
G['1'] = U(line((W / 2 + 30, 0), (W / 2 + 30, H)), Polygon([(W / 2 - 39, H), (W / 2 - 150, H - 96), (W / 2 - 150, H - 236), (W / 2 - 39, H - 150)]))
G['2'] = U(path((L, H - 214), (L, T), (R, T), (R, M + 6), (L, B + 60), c=88) if 0 else U(path((L, H - 214), (L, T), (R, T), (R, M - 10), c=88), Polygon([(W, M - 8), (W - S, M - 8), (0, S - 30), (0, 0), (W, 0), (W, S), (208, S), (W, M - 30)])))
G['3'] = U(path((L, H - 206), (L, T), (R, T), (R, M), (150, M), c=80), path((150, M), (R, M), (R, B), (L, B), (L, 206), c=80))
G['4'] = U(line((R - 62, 0), (R - 62, H)), line((0, 190), (W, 190)), Polygon([(0, 121), (0, 262), (R - 100, H), (R - 100 + 31, H), (R - 62, H), (R - 62, H - 190), (150, 259), (150, 121)]))
G['5'] = U(line((0, T), (W - 26, T)), line((L, H), (L, 300)), path((L, 404), (R, 404), (R, B), (L, B), (L, 206), c=88))
G['6'] = U(path((R, H - 196), (R, T), (L, T), (L, M)), ring(t=404, c=88))
G['7'] = U(line((0, T), (W, T)), Polygon([(W, H), (W, H - 190), (250, 0), (96, 0), (W - 152, H - S), (W - 152, H)]))
G['8'] = U(ring(t=M + 12, c=78), ring(l=L + 14, r=R - 14, b=M + 12, c=78))
G['9'] = affinity.rotate(G['6'], 180, origin=(W / 2, H / 2))
G['.'] = box(0, 0, S, S); G[','] = Polygon([(0, S), (S, S), (S, 10), (60, -110), (0, -110), (30, 0), (0, 0)]); G[':'] = U(box(0, 60, S, 60 + S), box(0, 400, S, 400 + S))
G["'"] = G['’'] = Polygon([(0, H), (S, H), (S - 34, 440), (34, 440)]); G['-'] = box(0, M - 62, 270, M + 62); G['!'] = U(box(0, 0, S, S), Polygon([(0, H), (S, H), (S - 20, 220), (20, 220)]))
G['/'] = slab((330, H), (70, 0), 130); G['+'] = U(line((0, M), (400, M), w=124), line((200, M - 200), (200, M + 200), w=124)); G['×'] = U(slab((330, 520), (70, 130), 160), slab((70, 520), (330, 130), 160))
G['%'] = U(slab((500, H), (200, 0), 120), *[affinity.translate(affinity.scale(ring(c=90), .56, .5, origin=(0, 0)), x, y) for x, y in ((0, 350), (450, 0))])
G['&'] = G['+']
name = lambda ch: f'u{ord(ch):04X}'; fig = set('0123456789')
order, cmap, cs, adv = ['.notdef', 'space'], {32: 'space', 160: 'space'}, {}, {'.notdef': (500, 0), 'space': (250, 0)}
def put(n, g, a):
    p = T2CharStringPen(a, None)
    if g is not None:
        for q in getattr(g.simplify(.6), 'geoms', [g.simplify(.6)]):
            for r in [q.exterior, *q.interiors]:
                c = list(r.coords)[:-1]; p.moveTo(c[0]); [p.lineTo(k) for k in c[1:]]; p.closePath()
    cs[n] = p.getCharString()
put('.notdef', box(60, 0, 440, 700), 500); put('space', None, 250)
SB = dict(A=34, V=14, W=14, Y=14, X=18, T=22, L=52, K=52, J=30, Z=30, F=52, E=52); RB = dict(L=18, F=18, P=26, K=16, R=26, V=14, W=14, Y=14, X=18, T=22, A=34, E=34, Z=30)
for ch, g in G.items():
    x0, _, x1, _ = g.bounds; n = name(ch); l, r = SB.get(ch, 50), RB.get(ch, 50)
    if ch in fig: a = 552; g = affinity.translate(g, (a - (x1 - x0)) / 2 - x0, 0)      # figures all take the same width, so scores do not jitter
    else: g = affinity.translate(g, l - x0, 0); a = round(x1 - x0 + l + r)
    order.append(n); cmap[ord(ch)] = n; adv[n] = (a, 0); put(n, g, a)
    if ch.isalpha(): cmap[ord(ch.lower())] = n
f = FontBuilder(1000, isTTF=False); f.setupGlyphOrder(order); f.setupCharacterMap(cmap)
f.setupCFF('Tailboom', {'FullName': 'Tailboom'}, cs, {}); f.setupHorizontalMetrics({n: adv[n] for n in order}); f.setupHorizontalHeader(ascent=850, descent=-150)
f.setupNameTable({'familyName': 'Tailboom', 'styleName': 'Regular'}); f.setupOS2(sTypoAscender=850, sTypoDescender=-150, sTypoLineGap=0, usWinAscent=850, usWinDescent=150, sCapHeight=700, usWeightClass=700); f.setupPost()
K = [('L', 'T', -90), ('L', 'V', -80), ('L', 'Y', -90), ('A', 'V', -30), ('A', 'T', -20), ('T', 'A', -20), ('R', 'T', -20), ('R', 'Y', -20), ('F', 'A', -30), ('P', 'A', -18), ('T', 'O', -14), ('Y', 'O', -20), ('L', "'", -80)]
f.addOpenTypeFeatures('feature kern {' + ''.join(f'pos {name(a)} {name(b)} {v};' for a, b, v in K) + '} kern;')
f.font.flavor = 'woff2'; out = os.path.join(os.path.dirname(__file__), '../../fonts/tailboom.woff2'); f.save(out); print(os.path.getsize(out), 'bytes', len(order), 'glyphs')

# Everything in the camps, taken from Army film of the hamlets round Tuy Hoa, Quang Ngai, Ben Cat and Cu Chi (see README.md). Read by pack.py
from kit import *
CH = A((.16, .145, .135)); EARTHT = A((1.05, .98, .92))
def plinth(w, d, h=.26, lump=.03, x=0, z=0):      # beaten earth floor, its edges worn round
    pts = []; n = 28
    for k, (g, y) in enumerate(((.30, -.25), (.16, 0), (.05, h * .7), (-.10, h), (-.45, h + .01))):
        for i in range(n + 1): a = i / n * 2 * np.pi; c, s = math.cos(a), math.sin(a); e = .16; pts.append((x + np.sign(c) * abs(c) ** e * (w / 2 + g), y, z + np.sign(s) * abs(s) ** e * (d / 2 + g)))
    V = A(pts); V += (noise3(V, 1.6) * lump)[:, None] * A((1, .5, 1)); V = V.reshape(5, n + 1, 3); V[:, -1] = V[:, 0]; add(V.reshape(-1, 3), gridF(n + 1, 5, True), V.reshape(-1, 3)[:, [0, 2]] / 1.4 + np.repeat(np.arange(5) * .12, n + 1)[:, None], EARTH, EARTHT, stay=True); add([(x - w / 2 + .4, h + .012, z - d / 2 + .4), (x - w / 2 + .4, h + .012, z + d / 2 - .4), (x + w / 2 - .4, h + .012, z + d / 2 - .4), (x + w / 2 - .4, h + .012, z - d / 2 + .4)], [(0, 1, 2), (0, 2, 3)], [(0, 0), (0, d / 1.4), (w / 1.4, d / 1.4), (w / 1.4, 0)], EARTH, EARTHT * .9, stay=True)
def shutter(x, y, z, w, h, ang=.95):      # a mat window propped open on a stick
    d = A((0, -math.cos(ang), math.sin(ang))); o = A((0, math.sin(ang), math.cos(ang))); p = A((x, y, z)); V = [p + (-w / 2, 0, 0), p + (w / 2, 0, 0), p + (w / 2, 0, 0) + d * h, p + (-w / 2, 0, 0) + d * h]
    for sg in (1, -1): add(A(V) + o * .012 * sg, [(0, 2, 1), (0, 3, 2)] if sg > 0 else [(0, 1, 2), (0, 2, 3)], [(0, 0), (w / .8, 0), (w / .8, h / .8), (0, h / .8)], MAT, (.98, .94, .86), np.repeat([o * sg], 4, 0))
    for a, b in ((0, 1), (3, 2), (0, 3), (1, 2)): pole(V[a], V[b], .018, sides=4, seg=1, fine=True)
    pole(p + (w * .3, -h * .95, .03), p + (w * .3, 0, 0) + d * h * .9, .014, sides=4, seg=1, fine=True)
def jar(p, h=.6, tint=(.62, .36, .22), s=9, lid=False): r = h * .40; lathe([(r * .55, 0), (r * .86, h * .22), (r, h * .5), (r * .88, h * .76), (r * .55, h * .92), (r * .64, h), (r * .50, h * .97), (r * .45, h * .7)], p, s, PLAIN, A(tint) * rr(.8, 1.15), wob=.01); lid and lathe([(r * .75, h), (r * .5, h * 1.06), (0, h * 1.1)], p, s, WOOD, (.9, .85, .75))
def flatbasket(p, r=.62, fill=None, M=None, tint=(1.05, .98, .84)):
    lathe([(r * .94, 0), (r, .07), (r * .955, .072), (r * .90, .018), (0, .014)], p, 14, MAT, tint, M=M, tile=.5)
    if fill is not None: lathe([(r * .84, .02), (r * .6, .05), (0, .062)], p, 12, EARTH, fill, M=M, wob=.02, tile=.35)
def sackpile(p, n=(3, 2, 1), yaw=0, tint=(1.02, .97, .88)):
    M = rot(0, yaw)
    for j, m in enumerate(n):
        for i in range(m): bag(M @ A(((i - (m - 1) / 2) * .50 + rr(-.03, .03), .14 + j * .24, rr(-.04, .04))) + A(p), yaw + math.pi / 2 + rr(-.12, .12), (.42, .15, .24), A(tint) * rr(.82, 1.08))
def netting(roofs, n, tint=(.55, .82, .36)):      # branches cut that morning and thrown over the thatch
    for _ in range(n): at, out, down = roofs[R.integers(len(roofs))]; s, t = rr(.08, .92), rr(.1, .8); a = rr(-1.2, 1.2); sd = norm(np.cross(out, down)); frond(at(s, t) + out * .24, down * math.cos(a) + sd * math.sin(a), rr(1.0, 1.7), A(tint) * (1, rr(.88, 1.06), rr(.8, 1.1)), out, rr(.40, .62), .06)
def weights(at, out, W, L, step=1.5, th=.27):      # poles tied over the straw to hold it down in a blow
    n = max(2, int(W / step)); rail = lambda t: pole(at(.02, t) + out * th, at(.98, t) + out * th, .024, bend=.008, seg=3, sides=5)
    for t in (.32, .72): rail(t)
    for i in range(n): s = (i + .5) / n + rr(-.04, .04); pole(at(s, .08) + out * (th - .01), at(s, .99) + out * (th - .03), .021, bend=.01, seg=2, sides=4, fine=True)

@model('house')      # the farmhouse: mud on a bamboo lath, hipped straw roof, veranda along the front
def house():
    W, D, V, H = 7.4, 3.9, 1.5, 2.15; plinth(W + .9, D + V + .9, .28, z=V / 2); f = .28; z1 = D / 2; mt = (1.02, .97, .90)
    wall((W / 2, z1), (-W / 2, z1), f, f + H, MUD, [(.75, 1.85, f + .75, f + 1.65), (3.1, 4.3, f - .01, f + 1.85), (5.5, 6.6, f + .75, f + 1.65)], mt, .13, lump=.035, tile=1.7); wall((-W / 2, -z1), (W / 2, -z1), f, f + H, MUD, [(3.2, 4.1, f + .8, f + 1.5)], mt, .13, lump=.035, tile=1.7); wall((-W / 2, z1), (-W / 2, -z1), f, f + H, MUD, (), mt, .13, lump=.035, tile=1.7); wall((W / 2, -z1), (W / 2, z1), f, f + H, MUD, [(1.4, 2.3, f + .8, f + 1.5)], mt, .13, lump=.035, tile=1.7)
    for x in (2.4, -2.35): shutter(x, f + 1.70, z1 + .08, 1.15, .95, rr(.8, 1.1))
    for s, a in ((-1, .9), (1, 0)): box((s * .62 - (s < 0) * .18, f + .92, z1 + .10 + (s < 0) * .25), (.30, .92, .02), MAT, (.88, .80, .66), rot(0, -a), .8)
    for x in np.linspace(-W / 2 + .05, W / 2 - .05, 5): pole((x, .1, z1 + V), (x + rr(-.03, .03), f + 1.78, z1 + V), .065, WOOD, A((.9, .84, .74)) * rr(.8, 1.1), seg=2, sides=7)
    for x in (-W / 2, 0, W / 2): pole((x, f + H, z1), (x, f + 1.74, z1 + V + .3), .045, WOOD, (.8, .74, .64), sides=5)
    pole((-W / 2 - .4, f + 1.76, z1 + V), (W / 2 + .4, f + 1.76, z1 + V), .05, seg=4)
    o, y0, yr = .72, f + 1.48, 4.75; ze, xe, xr = z1 + V + .62, W / 2 + o, W / 2 - 1.55; zb = -z1 - o; zr = (z1 + V * .55 - z1) / 2 + .18
    a = slope((-xe, y0, ze), (xe, y0, ze), (xr, yr, zr), (-xr, yr, zr)); b = slope((xe, y0 + .18, zb), (-xe, y0 + .18, zb), (-xr, yr, zr), (xr, yr, zr)); c = slope((xe, y0 + .06, ze), (xe, y0 + .16, zb), (xr - .1, yr - .25, zr - .1), (xr - .1, yr - .25, zr + .1)); d = slope((-xe, y0 + .16, zb), (-xe, y0 + .06, ze), (-xr + .1, yr - .25, zr + .1), (-xr + .1, yr - .25, zr - .1))
    for s in (-1, 1):
        for q, zz in ((ze, 1), (zb, -1)):      # hips
            A0, B0 = A((s * xr, yr + .12, zr)), A((s * xe, y0 + (.1 if zz < 0 else 0) + .17, q))
            for i in range(9): t = (i + .3) / 9; p = A0 + (B0 - A0) * t; strip(p + (0, .07, 0), norm(B0 - A0), norm(np.cross(B0 - A0, (0, 1, 0))), norm(A((s * .5, 1, zz * .5))), .78, .62, FRINGE, straw(1.), (-.01, .03, .04))
    ridge((-xr - .25, yr + .14, zr), (xr + .25, yr + .14, zr), .17, pitch=.95); weights(a[0], a[1], W, 4); weights(b[0], b[1], W, 4)
    box((-2.4, f + .40, z1 + .85), (.80, .035, .22), WOOD, (1.05, 1, .92), tile=.8); [box((-2.4 + s * .6, f + .20, z1 + .85), (.04, .20, .16), WOOD, (.8, .76, .7)) for s in (-1, 1)]; jar((3.0, f, z1 + .75), .62); jar((3.35, f, z1 + 1.15), .48, (.52, .32, .22)); jar((2.62, f, z1 + 1.15), .38, (.58, .42, .30), lid=True); sackpile((-3.25, f, z1 + .62), (2, 1), 1.4)

@model('hut')      # one room, woven walls, a straight gable, a cook lean-to black with smoke
def hut():
    W, D, H = 5.0, 3.5, 1.95; f = .18; plinth(W + .7, D + .7, f); zl, xl = D / 2, W / 2; yr = 4.1; k = (1.04, .98, .86)
    wall((xl, zl), (-xl, zl), f, f + H, MAT, [(1.95, 2.95, f - .01, f + 1.72), (3.6, 4.4, f + .75, f + 1.45)], k); wall((-xl, -zl), (xl, -zl), f, f + H, MAT, (), k); g = lambda s: f + H + (yr - f - H - .1) * (1 - abs(s / D * 2 - 1)); wall((-xl, zl), (-xl, -zl), f, f + H, MAT, (), k, top=g, step=.44); wall((xl, -zl), (xl, zl), f, f + H, MAT, [(1.3, 2.2, f + .8, f + 1.4)], k, top=lambda s: g(s), step=.44)
    for x in (-xl, -.55, .55, xl):
        for z in (-zl, zl): pole((x, 0, z * 1.02), (x, f + H + .05, z * 1.02), .052, WOOD if abs(x) > 1 else BAMBOO, None if abs(x) < 1 else (.85, .78, .68), sides=6)
    for z in (-1, 1):
        for y in (.55, 1.25): pole((-xl - .1, f + y, z * (zl + .06)), (-.55 if z > 0 else xl + .1, f + y + rr(-.04, .04), z * (zl + .06)), .022, sides=4, seg=1, fine=True); z > 0 and pole((.55, f + y, zl + .06), (xl + .1, f + y, zl + .06), .022, sides=4, seg=1, fine=True)
    for s in (-1, 1): pole((s * (xl + .02), .05, 0), (s * (xl + .02), yr, 0), .055, seg=2)
    shutter(-1.5, f + 1.5, zl + .05, .85, .75, 1.1); box((-.95, f + .84, zl + .36), (.46, .84, .015), MAT, (.92, .85, .70), rot(0, 1.15), .8)
    y0 = f + 1.42; ze, xe = zl + .78, xl + .62; a = slope((-xe, y0, ze), (xe, y0, ze), (xe - .05, yr, 0), (-xe + .05, yr, 0), leaf=PALM, tone=1.0); b = slope((xe, y0, -ze), (-xe, y0, -ze), (-xe + .05, yr, 0), (xe - .05, yr, 0), leaf=PALM); ridge((-xe, yr + .13, 0), (xe, yr + .13, 0), .13, leaf=PALM, pitch=1.05); weights(a[0], a[1], W, 3, 1.7); weights(b[0], b[1], W, 3, 1.7)
    for s in (-1, 1):
        for z in (-1, 1): pole((s * (xe + .02), y0 - .12, z * (ze + .1)), (s * (xe + .02), yr + .42, -z * .24), .035)      # barge poles cross over the ridge
    X = xl + 1.5; slope((xl + 1.95, 1.20, 1.3), (xl + 1.95, 1.20, -1.3), (xl + .02, 2.05, -1.3), (xl + .02, 2.05, 1.3), .10, leaf=PALM, tone=.62, shag=1.3); [pole((X + .2, 0, z), (X + .2, 1.42, z), .045) for z in (-1.1, 1.1)]; box((X + .1, .55, -1.12), (.75, .55, .02), MAT, (.45, .40, .34)); hearthset((X - .4, 0, .2)); jar((X + .1, 0, -.75), .5)

def hearthset(p, big=False):
    p = A(p, float)
    for i in range(3 if not big else 7): a = i / (3 if not big else 7) * 6.283 + .4; q = .22 if not big else .5; lathe([(.10, 0), (.12, .09), (.07, .17), (0, .19)], p + (math.cos(a) * q, 0, math.sin(a) * q), 6, EARTH, (.45, .42, .40), wob=.03)
    lathe([(.52 if not big else .9, .0), (.35 if not big else .55, .035), (0, .05)], p, 10, PLAIN, (.30, .28, .27), wob=.03)
    for i in range(5 if not big else 9): a = i * 2.5; pole(p + (math.cos(a) * (.5 if not big else .8), .04, math.sin(a) * (.5 if not big else .8)), p + (math.cos(a) * .06, .08, math.sin(a) * .06), .024, WOOD, CH * rr(1, 2.4), sides=5, seg=1)
    lathe([(.15 if not big else .3, .05), (.08, .10), (0, .11)], p, 8, EMBER, (1., .30, .06)); lathe([(.10, .20), (.19, .25), (.215, .33), (.18, .42), (.20, .44), (.15, .42), (0, .40)], p, 10, PLAIN, (.12, .115, .11))

@model('granary')      # rice store on stilts, out of reach of rats and water
def granary():
    W, D, F = 3.1, 2.5, 1.35
    for x in (-1, 0, 1):
        for z in (-1, 1): pole((x * W / 2, -.1, z * D / 2), (x * W / 2, F, z * D / 2), .085, WOOD, A((.9, .84, .76)) * rr(.8, 1.1), sides=7); lathe([(.26, F - .22), (.06, F - .10)], (x * W / 2, 0, z * D / 2), 9, PLAIN, (.55, .53, .48))
    for z in (-1, 1): pole((-W / 2 - .35, F + .03, z * D / 2), (W / 2 + .3, F + .03, z * D / 2), .06)
    for i in range(6): x = -W / 2 + i * W / 5; pole((x, F + .10, -D / 2 - .30 - rr(0, .15)), (x, F + .10, D / 2 + .62 + rr(0, .2)), .04, sides=5)
    box((0, F + .16, .15), (W / 2 + .08, .02, D / 2 + .40), MAT, (.8, .74, .62), tile=.8); f = F + .18; H = 1.45; yr = f + 2.9; k = (.98, .90, .76); wall((W / 2, D / 2), (-W / 2, D / 2), f, f + H, MAT, [(1.15, 1.95, f + .1, f + 1.15)], k); wall((-W / 2, -D / 2), (W / 2, -D / 2), f, f + H, MAT, (), k); g = lambda s: f + H + 1.32 * (1 - abs(s / D * 2 - 1)); wall((-W / 2, D / 2), (-W / 2, -D / 2), f, f + H, MAT, (), k, top=g, step=.42); wall((W / 2, -D / 2), (W / 2, D / 2), f, f + H, MAT, (), k, top=g, step=.42)
    for x in (-1, 1):
        for z in (-1, 1): pole((x * W / 2, F, z * D / 2 * 1.02), (x * W / 2, f + H, z * D / 2 * 1.02), .045)
    y0 = f + .98; ze, xe = D / 2 + .62, W / 2 + .5; a = slope((-xe, y0, ze), (xe, y0, ze), (xe, yr, 0), (-xe, yr, 0)); b = slope((xe, y0, -ze), (-xe, y0, -ze), (-xe, yr, 0), (xe, yr, 0)); ridge((-xe - .05, yr + .13, 0), (xe + .05, yr + .13, 0), .15, pitch=1.4); weights(a[0], a[1], W, 3); weights(b[0], b[1], W, 3); ladder((.05, 0, D / 2 + 1.25), (.05, F + .25, D / 2 + .50), .5); jar((-1.0, 0, .3), .62); sackpile((.8, 0, -.1), (2, 1))
def ladder(a, b, w=.5, over=.35):
    a, b = A(a, float), A(b, float); L = np.linalg.norm(b - a); s, _ = frame(b - a); s = norm(A((s[0], 0, s[2]))); e = norm(b - a) * over
    for g in (-1, 1): pole(a + s * g * w / 2, b + e + s * g * w / 2 * .9, .034, bend=.006, seg=3)
    n = int(L / .33)
    for i in range(n): p = a + (b - a) * (i + .7) / n; pole(p - s * (w / 2 + .08 + rr(0, .05)), p + s * (w / 2 + .08 + rr(0, .05)), .019, sides=4, seg=1, bend=.01)

@model('shelter')      # guerrilla mess: a low roof on posts with no walls, tables under it, fresh branches on top
def shelter():
    W, D, yr, y0 = 6.6, 3.0, 2.75, 1.22; ze, xe = D / 2 + .62, W / 2 + .5
    for x in np.linspace(-W / 2, W / 2, 4): [pole((x, -.1, z * D / 2), (x, 1.62, z * D / 2), .055, WOOD, A((.8, .75, .66)) * rr(.8, 1.1)) for z in (-1, 1)]; pole((x, 1.60, -D / 2 - .1), (x, 1.60, D / 2 + .1), .04)
    for x in (-W / 2, W / 2): pole((x, 0, 0), (x, yr, 0), .055)
    for z in (-1, 1): pole((-xe, 1.60, z * D / 2), (xe, 1.60, z * D / 2), .045, seg=4)
    a = slope((-xe, y0, ze), (xe, y0, ze), (xe, yr, 0), (-xe, yr, 0), .10, leaf=PALM, tone=.86, shag=1.25, sag=.09); b = slope((xe, y0, -ze), (-xe, y0, -ze), (-xe, yr, 0), (xe, yr, 0), .10, leaf=PALM, tone=.86, shag=1.25, sag=.09); ridge((-xe, yr + .08, 0), (xe, yr + .08, 0), .10, .9, PALM, sticks=False); netting([a, b], 15)
    for x in (-1.1, 1.3):      # split bamboo tables with a bench either side
        for i in range(6): pole((x - .95, .78, -.30 + i * .12), (x + .95, .78, -.30 + i * .12), .034, sides=4, seg=1)
        for sx in (-.75, .75): [pole((x + sx, 0, sz * .28), (x + sx, .76, sz * .28), .030, sides=5, seg=1) for sz in (-1, 1)]
        for sz in (-1, 1): [pole((x - .95, .44, sz * (.72 + i * .10)), (x + .95, .44, sz * (.72 + i * .10)), .032, sides=4, seg=1) for i in range(2)]; [pole((x + sx, 0, sz * .77), (x + sx, .43, sz * .77), .030, sides=4, seg=1) for sx in (-.7, .7)]
    hammock((-W / 2 + .02, 1.35, 1.35), (-W / 2 + .02, 1.35, -1.35)); sackpile((2.9, 0, -.7), (3, 2), 1.57); box((2.85, .22, .75), (.42, .20, .24), WOOD, (.72, .74, .52), tile=.8)
def hammock(a, b, tint=(.42, .50, .30)):
    a, b = A(a, float), A(b, float); n = 9; w = .85; s = norm(np.cross(b - a, (0, 1, 0))); V = []
    for i in range(n):
        t = i / (n - 1); c = a + (b - a) * t - (0, .75 * 4 * t * (1 - t), 0) * A(1.); q = w * (4 * t * (1 - t)) ** .4 / 2 + .02
        for j in range(5): u = j / 2 - 1; V.append(c + s * u * q * .8 + (0, .22 * u * u * (4 * t * (1 - t)), 0))
    F = gridF(5, n); add(V, F, [(j / 4 * .8, i / (n - 1) * 2.5) for i in range(n) for j in range(5)], CLOTH, tint)

@model('ruin')      # what is left after a strike: posts, one corner of mud wall, a roof on the ground
def ruin():
    W, D = 6.8, 4.2; n = 13; V = []
    for j in range(n):
        for i in range(n): x, z = (i / (n - 1) - .5) * (W + 2), (j / (n - 1) - .5) * (D + 2); e = min(1, 2.2 * min(1 - abs(x) / (W / 2 + 1), 1 - abs(z) / (D / 2 + 1))); V.append((x + rr(-.15, .15) * e, -.12 + e * (.20 + .10 * float(noise3(A((x, 0, z)), .9))), z + rr(-.15, .15) * e))
    V = A(V); add(V, gridF(n, n, True), V[:, [0, 2]] / 1.4, EARTH, [CH * 1.6 * (1 - k) + A((.42, .40, .38)) * k for k in (.5 + .5 * noise3(V, 1.3))[:, None]], stay=True); mt = A((.55, .47, .40)); jag = lambda s0, h, w: (lambda s: max(.35, h * (1 - s / w) + .35 * float(noise3(A((s * 2.2, s0, 0))))))
    wall((-W / 2, D / 2), (-W / 2, -D / 2), 0, 1.6, MUD, (), mt, .13, .4, .03, 1.7, jag(3, 1.5, D * 1.3)); wall((-W / 2, -D / 2), (W / 2, -D / 2), 0, 1.6, MUD, [(2.6, 3.4, .75, 2)], mt * .85, .13, .4, .03, 1.7, lambda s: max(.3, 1.75 - .13 * s + .4 * float(noise3(A((s * 1.9, 9, 0))))))
    for x in np.linspace(-W / 2, W / 2, 5):
        for z in (-D / 2, 0, D / 2):
            if R.random() < .85: h = rr(.7, 2.9); pole((x, -.1, z), (x + rr(-.25, .25), h, z + rr(-.25, .25)), .065, WOOD, CH * rr(.8, 1.7), sides=6, seg=2, taper=.6)
    for _ in range(12): x, z, a = rr(-3, 3.2), rr(-2, 2), rr(0, 6.28); L = rr(1.2, 3.2); y = rr(.1, .3); pole((x, y, z), (x + math.cos(a) * L, y + rr(-.05, .9), z + math.sin(a) * L), rr(.03, .06), WOOD, CH * rr(.8, 2), sides=5)
    slope((.2, .10, 2.7), (3.9, .14, 2.3), (3.5, 1.15, -.3), (.6, .85, .1), .09, tone=.36, shag=1.7, sag=.16); slope((3.3, .1, -1.9), (.5, .1, -2.2), (.7, .70, -.5), (3.2, .95, -.6), .09, tone=.26, shag=1.7, sag=.16); jar((-2.6, .1, 1.4), .55, (.35, .25, .2)); jar((-2.0, .1, 1.7), .4, (.3, .22, .18))

def tower_frame(b, t, F, top, tiers, r=.075):
    leg = lambda sx, sz, y: A((sx * (b + (t - b) * min(y / F, 1)), y, sz * (b + (t - b) * min(y / F, 1)))); C = [(-1, 1), (1, 1), (1, -1), (-1, -1)]
    for c in C: P = [leg(*c, y) + (rr(-.02, .02), 0, rr(-.02, .02)) for y in (0, F * .5, F)] + [leg(*c, top)]; P[0][1] = -.35; tube(P, [r, r * .95, r * .85, r * .7], BAMBOO, bam(1.), 7)
    ys = np.linspace(.15, F - .30, tiers + 1)
    for i in range(4):
        p, q = C[i], C[(i + 1) % 4]; e = A((p[0] + q[0], 0, p[1] + q[1])) / 2 * r * 1.7
        for j, y in enumerate(ys):
            if j: a, c = leg(*p, y) + e, leg(*q, y) + e; d = norm(c - a); pole(a - d * rr(.12, .34), c + d * rr(.12, .34), .042, sides=5); [lash(v - e * .4, (0, 1, 0), r * 1.35, .13) for v in (a, c)]
        for j in range(tiers): y0, y1 = ys[j] + .12, ys[j + 1] - .02; pole(leg(*p, y0) + e, leg(*q, y1) + e, .036, sides=5); pole(leg(*q, y0) + e * 1.9, leg(*p, y1) + e * 1.9, .036, sides=5)
    return leg
def deck(h, F, n=17, over=.18):      # joists that run on past the edge, split bamboo laid across
    for i in range(5): x = -h + i * h / 2; pole((x, F - .10, -h - over - rr(0, .22)), (x, F - .10, h + over + rr(0, .22)), .045, sides=5)
    for i in range(n): z = -h + (i + .5) * 2 * h / n; pole((-h - rr(.02, .16), F - .035, z), (h + rr(.02, .16), F - .035, z), h / n * .98, sides=4, seg=1, bend=.004)
def shellgong(p): lathe([(.055, -.42), (.06, -.40), (.055, -.02), (.02, 0)], p, 8, PLAIN, (.62, .47, .20)); pole(p, A(p) + (0, .28, 0), .006, CLOTH, (.4, .35, .25), sides=3, seg=1)
def flag(p, w=1.05, h=.68):      # the front's colours: red over blue, a yellow star
    p = A(p, float); n, m = 13, 9; ys = np.unique(np.r_[np.linspace(0, 1, m), .5]); P = lambda u, v: p + (u * w, -v * h, 0)
    for lo, hi, c in ((0, .5, (.62, .055, .045)), (.5, 1, (.085, .19, .42))): vs = ys[(ys >= lo) & (ys <= hi)]; [add([P(i / (n - 1), v) for v in vs for i in range(n)], gridF(n, len(vs), sg > 0), [(i / (n - 1), v) for v in vs for i in range(n)], FLAG, c, np.repeat([(0, 0, sg)], n * len(vs), 0)) for sg in (1, -1)]
    for sg in (1, -1):
        c = A((.5, .5)); pt = [c] + [c + A((math.sin(i * math.pi / 5) * (.27 if i % 2 == 0 else .105) * h / w, -math.cos(i * math.pi / 5) * (.27 if i % 2 == 0 else .105))) for i in range(10)]; add([P(*q) + (0, 0, sg * .008) for q in pt], [(0, 1 + i, 1 + (i + 1) % 10)[::-sg] for i in range(10)], pt, FLAG, (.90, .66, .08), np.repeat([(0, 0, sg)], 11, 0))

FLOOR = 6.06 / 1.36      # where the game stands the lookout
@model('tower')      # the hamlet watchtower: four splayed poles, matting and sandbags round the top, a straw hat of a roof
def tower():
    F, h = FLOOR, 1.18; top = F + 1.86; leg = tower_frame(1.62, h - .06, F, top, 3); deck(h, F)
    for (a, b) in (((h, h), (-h, h)), ((h, -h), (h, h)), ((-h, h), (-h, -h)), ((-h, -h), (h, -h))): wall(a, b, F - .02, F + .80, MAT, [(1.70, 2.22, F - .1, F + .9)] if a[1] < 0 and b[1] < 0 else (), (1.0, .93, .80), .05, .6)
    for y in (.02, .42, .82):
        for i, (x, z) in enumerate(((0, 1), (1, 0), (0, -1), (-1, 0))): q = h + .055; e = rr(.08, .22); hi = q + e; (i != 2 or y == .02) and pole(A((-hi if z else x * q, F + y, z * q if z else -hi)), A((hi if z else x * q, F + y, z * q if z else hi)), .034, sides=5)
    bags([(-h + .1, h - .10), (h - .1, h - .10)], 1, F + .80, tint=None); bags([(h - .08, h - .35), (h - .08, -h + .5)], 1, F + .80); bags([(-h + .08, -h + .5), (-h + .08, h - .35)], 1, F + .80); bags([(-h + .3, h - .28), (h - .3, h - .28)], 2, F)
    e, y0, yr = h + .74, F + 1.62, F + 3.0; q = .12; sl = [slope((-e, y0, e), (e, y0, e), (q, yr, q), (-q, yr, q), .12, tone=1.02, shag=1.35, eave=.42), slope((e, y0, e), (e, y0, -e), (q, yr, -q), (q, yr, q), .12, tone=.98, shag=1.35, eave=.42), slope((e, y0, -e), (-e, y0, -e), (-q, yr, -q), (q, yr, -q), .12, tone=1., shag=1.35, eave=.42), slope((-e, y0, -e), (-e, y0, e), (-q, yr, q), (-q, yr, -q), .12, tone=.96, shag=1.35, eave=.42)]
    for sx in (-1, 1):
        for sz in (-1, 1): [strip(A((sx * (q + (e - q) * t), yr + (y0 - yr) * t + .20, sz * (q + (e - q) * t))), (sx * e, y0 - yr, sz * e), (sx, 0, -sz), (sx * .5, 1, sz * .5), .62, .55, FRINGE, straw(1.02), (-.02, .02, .03)) for t in (.05, .27, .5, .73, .9)]
    lathe([(.30, yr - .10), (.24, yr + .12), (.13, yr + .24), (.10, yr + .42), (.15, yr + .60), (0, yr + .62)], (0, 0, 0), 9, THATCH, (.95, .9, .8), wob=.03); lash((0, yr + .30, 0), (0, 1, 0), .15, .07)
    for a in range(4): z = [(0, 1), (1, 0), (0, -1), (-1, 0)][a]; [strip(A((z[0] * .12, yr + .18, z[1] * .12)), (z[0], -1.1, z[1]), (z[1], 0, z[0]), (z[0], 1, z[1]), .55, .55, FRINGE, straw(1.05), (0, .02, .03))]
    for sx in (-1, 1): pole((sx * (h - .06), top, -h - .4), (sx * (h - .06), top, h + .4), .04); pole((-h - .4, top + .05, sx * (h - .06)), (h + .4, top + .05, sx * (h - .06)), .04)
    ladder((.72, 0, -2.75), (.72, F, -h - .14), .5, .75); shellgong((-h + .25, F + 1.72, h + .30)); pole((h + .10, F - .3, h + .10), (h + .22, F + 4.35, h + .20), .032, seg=3); flag((h + .24, F + 4.28, h + .20)); netting(sl, 5); [frond((x, F + .55, h + .12), (x * .3, -1, .15), 1.0, (.55, .80, .36), (0, .1, 1), .42, 0) for x in (-.7, .2, .85)]
@model('lookout')      # put up in an afternoon: raw timber, a leaf lean-to, branches everywhere
def lookout():
    F, h = FLOOR, 1.10; top = F + 1.45; b = 1.28; C = [(-1, 1), (1, 1), (1, -1), (-1, -1)]; bark = lambda: A((.92, .86, .76)) * rr(.75, 1.1); L = []
    for i, c in enumerate(C): t = F + (2.35 if c[1] > 0 else 1.72); P = [A((c[0] * (b + (h - b) * min(1, y / F)) + rr(-.07, .07), y, c[1] * (b + (h - b) * min(1, y / F)) + rr(-.07, .07))) for y in (-.3, F * .33, F * .66, F, t)]; tube(P, [.105, .10, .09, .08, .06], WOOD, bark(), 7, tile=1.); L.append(P)
    at = lambda i, y: A([np.interp(y, [p[1] for p in L[i]], [p[k] for p in L[i]]) for k in range(3)])
    for i in range(4):
        j = (i + 1) % 4; o = A((C[i][0] + C[j][0], 0, C[i][1] + C[j][1])) / 2 * .13
        for y in (1.55, 3.0, F - .18): a, c = at(i, y + rr(-.1, .1)) + o, at(j, y + rr(-.1, .1)) + o; d = norm(c - a); pole(a - d * rr(.15, .45), c + d * rr(.15, .45), .05, WOOD, bark(), sides=6); [lash(v - o * .5, (0, 1, 0), .115, .12) for v in (a, c)]
        pole(at(i, .35) + o, at(j, 2.9) + o, .042, WOOD, bark()); i % 2 and pole(at(j, 1.7) + o * 1.8, at(i, F - .3) + o * 1.8, .042, WOOD, bark())
    deck(h + .08, F, 15, .24)
    for i in (0, 1, 3): j = (i + 1) % 4; o = A((C[i][0] + C[j][0], 0, C[i][1] + C[j][1])) / 2 * .10; [pole(at(i, F + y) + o - norm(at(j, F) - at(i, F)) * .2, at(j, F + y) + o + norm(at(j, F) - at(i, F)) * .2, .038) for y in (.45, .85)]; [frond(at(i, F + .92) * (1 - t) + at(j, F + .92) * t + o * 1.5, norm(o) * .15 + A((rr(-.2, .2), -1, rr(-.2, .2))), 1.05, (.50, .78, .34), norm(o), .46, 0) for t in (.12, .38, .62, .88)]
    a = slope((h + .62, F + 1.50, -h - .60), (-h - .62, F + 1.50, -h - .60), (-h - .62, F + 2.32, h + .55), (h + .62, F + 2.32, h + .55), .08, leaf=PALM, tone=.9, shag=1.6, sag=.10); netting([a], 11); [strip((x, F + 2.42, h + .50), (0, -1, .35), (1, 0, 0), (0, .3, 1), rr(.35, .5), .62, PALM, straw(.85), (0, .02, .04)) for x in np.linspace(-1.5, 1.5, 6)]
    bags([(-h + .15, h - .15), (h - .15, h - .15)], 3, F, .0); ladder((-.35, 0, -2.15), (-.35, F, -h - .16), .46, .7); shellgong((h - .2, F + 2.0, h + .2)); [frond(at(i, y), (rr(-1, 1), .4, rr(-1, 1)), 1.2, (.5, .75, .34), (0, 1, 0), .5, .4) for i, y in ((0, 2.3), (1, 3.3), (2, 2.7))]

@model('bunker')      # logs under a yard of earth, a slit at knee height, weeds let grow over it
def bunker():
    n, m = 19, 17; X, Z = 3.0, 2.6; V = []
    for j in range(m):
        for i in range(n): u, w = i / (n - 1) * 2 - 1, j / (m - 1) * 2 - 1; x, z = u * X, w * Z; r = math.hypot(u, w); k = max(0, 1 - r ** 2.6); front = 1 / (1 + math.exp(-(1.28 - z - .12 * math.sin(x * 3)) * 9)); keep = max(front, min(1, max(0, (abs(x) - 1.45) * 2.2))); y = (1.38 * k ** .55 * keep) + .10 * float(noise3(A((x, 0, z)), 1.4)) * min(1, k * 3) - .22 * (k <= 0) - .06; V.append((x, y, z))
    V = A(V); g = (np.clip(noise3(V, .8) * 1.6 + .25, 0, 1) * np.clip(V[:, 1] * 1.6, 0, 1))[:, None]; add(V, gridF(n, m, True), V[:, [0, 2]] / 1.3 + V[:, 1:2] * .4, EARTH, A((.98, .95, .9)) * (1 - g) + A((.50, .78, .42)) * g, stay=True)
    for i, y in enumerate((.16, .98, 1.14)): pole((-1.75 - rr(0, .3), y, 1.40 + .02 * i), (1.75 + rr(0, .3), y + .02, 1.40 + .02 * i), .095, WOOD, A((.85, .8, .7)) * rr(.8, 1.1), sides=7)
    for i in range(8): pole((-1.55 + i * .44, 1.27 + rr(-.02, .02), 1.62 + rr(0, .22)), (-1.55 + i * .44, 1.30, .2), .085, WOOD, A((.9, .84, .74)) * rr(.75, 1.1), sides=6)
    for x in (-1.6, -.55, .55, 1.6): pole((x, 0, 1.36), (x, 1.15, 1.36), .085, WOOD, (.75, .7, .62), sides=6)
    add([(-1.7, -.05, 1.24), (1.7, -.05, 1.24), (1.7, 1.2, 1.24), (-1.7, 1.2, 1.24)], [(0, 1, 2), (0, 2, 3)], [(0, 0), (2, 0), (2, 1), (0, 1)], EARTH, (.05, .045, .04)); bags([(-1.9, 1.72), (-.7, 1.60), (.7, 1.60), (1.9, 1.72)], 2, 0)
    for _ in range(13): a = rr(0, 6.28); x, z = rr(-1.9, 1.9), rr(-1.3, 1.1); frond((x, 1.42 - .12 * x * x * .5, z), (math.cos(a), 0, math.sin(a)), rr(1.1, 1.7), (.50, .78, .34), (0, 1, 0), .55, .22)
@model('parapet')      # spoil thrown up in front of a trench, bags along the lip
def parapet():
    n, m = 15, 8; V = []
    for j in range(m):
        for i in range(n): u, w = i / (n - 1) * 2 - 1, j / (m - 1) * 2 - 1; k = max(0, 1 - abs(u) ** 3) * max(0, 1 - w * w) ** .8; x, z = u * 2.5, w * .95 + .28 * u * u * -1; V.append((x, -.10 + .74 * k + .09 * float(noise3(A((x, 0, z)), 1.8)) * min(1, k * 3), z))
    V = A(V); g = (np.clip(noise3(V + 9, .8) * 1.5, 0, .8) * np.clip(V[:, 1] * 2, 0, 1))[:, None]; add(V, gridF(n, m, True), V[:, [0, 2]] / 1.3, EARTH, A((1, .95, .9)) * (1 - g) + A((.55, .80, .42)) * g, stay=True); bags([(-1.7, -.35), (-.6, -.18), (.6, -.18), (1.7, -.35)], 2, .50, 0)
@model('bagwall')
def bagwall(): bags([(-1.9, .22), (-1.0, .02), (1.0, .02), (1.9, .22)], 5, 0, .015)

def stake(p, q, r=.034, sides=5): p, q = A(p, float), A(q, float); tube([p, q], [r, r * .8], BAMBOO, bam(1.04), sides, True, 1.2, tip=.11)
@model('palisade')      # the leaning fence of cut bamboo in the 1962 film, 2.4 m a length
def palisade():
    for i in range(23): x = -1.2 + (i + rr(.1, .9)) * 2.4 / 23; k = i % 3; lean = (rr(.35, .8), rr(.20, .55), rr(-.15, .25))[k]; h = (rr(1.35, 1.75), rr(1.5, 2.0), rr(1.3, 1.9))[k]; stake((x - lean * .4, -.22, rr(-.10, .10)), (x + lean * .6, h, rr(.02, .22) + .16 * (k == 1)), rr(.027, .042))
    for y in (.55, 1.12): pole((-1.34, y + rr(-.03, .03), -.10), (1.34, y + rr(-.03, .03), -.10), .036, sides=5)
    for i in range(6): x = -1.1 + i * .44 + rr(-.1, .1); stake((x, -.1, .55 + rr(-.05, .25)), (x + rr(-.12, .12), rr(.45, .75), 1.15 + rr(0, .25)), .024, 4)      # a row of short ones low down, points outward
@model('fence')      # garden fence: split bamboo pushed in the ground and woven through three rails
def fence():
    for i in range(17): x = -1.2 + (i + rr(.15, .85)) * 2.4 / 17; h = rr(.85, 1.30); pole((x, -.12, .02 * (-1) ** i), (x + rr(-.10, .10), h, .02 * (-1) ** i + rr(-.05, .05)), rr(.014, .022), sides=4, seg=1, fine=i % 3 == 2)
    for y in (.28, .60, .92): pole((-1.3, y + rr(-.05, .05), 0), (1.3, y + rr(-.05, .05), 0), .018, sides=4)
    for x in (-1.15,): pole((x, -.2, 0), (x, 1.45, 0), .038, sides=5)
@model('gate')      # two poles, a beam and a hurdle left standing open
def gate():
    for s in (-1, 1): pole((s * 1.55, -.2, 0), (s * 1.55 + rr(-.04, .04), 3.0, 0), .075, sides=7); pole((s * 1.55, .02, -.9), (s * 1.55, 1.7, 0), .045)
    pole((-2.05, 2.72, .06), (2.05, 2.78, .06), .06, seg=3); pole((-1.9, 2.42, -.05), (1.9, 2.40, -.05), .045, seg=3); [lash((s * 1.55, 2.72, 0), (0, 1, 0), .11, .16) for s in (-1, 1)]
    M = rot(0, -1.15); o = A((1.5, 0, .05)); T = lambda *p: M @ A(p) + o
    for y in (.25, .85, 1.45): pole(T(0, y, 0), T(-2.6, y - .05, 0), .032, sides=5)
    for i in range(13): x = -.1 - i * .2; pole(T(x, .1, .03 * (-1) ** i), T(x + rr(-.05, .05), rr(1.55, 1.85), .03 * (-1) ** i), .022, sides=4, seg=1)
    pole(T(-.05, .2, 0), T(-2.5, 1.5, 0), .03)

@model('well')
def well():
    lathe([(1.0, -.1), (.92, .08), (.74, .16), (.72, .66), (.68, .74), (.55, .74), (.52, .62), (.52, .05)], (0, 0, 0), 14, MUD, (.92, .86, .78), wob=.05, tile=1.2); lathe([(.53, .30), (0, .30)], (0, 0, 0), 12, PLAIN, (.03, .045, .05)); a = [(-.75, 0, -.4), (.75, 0, -.4)]
    for s in (-1, 1): pole((s * .85, -.1, 0), (s * .80, 1.95, 0), .055)
    pole((-1.05, 1.78, 0), (1.05, 1.82, 0), .045); pole((.05, 1.78, 0), (.05, .85, 0), .010, CLOTH, (.55, .47, .33), sides=4, seg=1); lathe([(.10, .58), (.14, .86), (.125, .85), (.09, .62)], (.05, 0, 0), 9, WOOD, (.9, .85, .75)); jar((1.25, 0, .5), .5); lathe([(.14, 0), (.19, .30), (.17, .29), (.12, .04)], (-1.2, 0, .55), 10, WOOD, (.95, .9, .8)); pole((-1.75, .05, .3), (-.2, .10, 1.25), .028)
@model('hearth')      # the big outdoor fire
def hearth():
    hearthset((0, 0, 0), True)
    for a in (.3, 2.4, 4.5): pole((math.cos(a) * .95, 0, math.sin(a) * .95), (math.cos(a) * -.05, 1.65, math.sin(a) * -.05), .034, tint=bam(.7))
    pole((0, 1.55, 0), (0, .50, 0), .009, PLAIN, (.12, .12, .12), sides=4, seg=1); lathe([(.12, .20), (.29, .26), (.33, .40), (.28, .54), (.31, .57), (.26, .55), (0, .50)], (0, 0, 0), 12, PLAIN, (.11, .105, .10)); [pole((1.15 + rr(-.1, .1), .06 + .11 * j, -.7 + i * .11 + j * .05), (2.0 + rr(-.1, .1), .06 + .11 * j, -.7 + i * .11 + j * .05), .05, WOOD, A((.95, .88, .78)) * rr(.7, 1.1), sides=5, seg=1) for j in range(3) for i in range(6 - j)]; lathe([(.10, 0), (.16, .16), (.15, .16), (.09, .02)], (-1.0, 0, .6), 9, PLAIN, (.55, .54, .50)); box((-1.25, .15, -.3), (.32, .15, .16), WOOD, (.85, .8, .7), rot(0, .4))
@model('wash')      # black pyjamas on a line
def wash():
    for x in (-2, 2): pole((x, -.1, 0), (x + rr(-.08, .08), 1.95, 0), .042)
    pole((-2.15, 1.80, 0), (2.15, 1.80, 0), .018, bend=.01, seg=5)
    def cloth(x, w, h, c, legs=False):
        for (x0, ww) in ([(x, w)] if not legs else [(x - w * .27, w * .44), (x + w * .27, w * .44)]): n, m = 5, 6; add([(x0 + (i / (n - 1) - .5) * ww * (1 + .12 * j / m), 1.79 - j / (m - 1) * h, .03 * math.sin(i * 2.1 + x * 5)) for j in range(m) for i in range(n)], gridF(n, m, True), [(i / (n - 1), j / (m - 1)) for j in range(m) for i in range(n)], HANG, c)
    blk = lambda: A((.085, .085, .095)) * rr(.8, 1.7); cloth(-1.55, .55, .72, blk()); cloth(-1.55, .95, .22, blk()); cloth(-.75, .50, .95, blk(), True); cloth(.0, .55, .70, (.78, .76, .70)); cloth(.0, .92, .20, (.76, .74, .68)); cloth(.72, .50, .98, blk(), True); cloth(1.35, .35, .85, (.42, .10, .09)); cloth(1.72, .28, .60, (.22, .27, .17))
@model('rack')      # flat baskets of rice and chillies put out to dry
def rack():
    for z in (-.55, .55): pole((-1.6, .55, z), (1.6, .57, z), .032); [pole((x, 0, z), (x, .62, z), .03, sides=5, seg=1) for x in (-1.4, 0, 1.4)]
    for x, c in ((-1.0, (1.55, 1.75, 1.75)), (.05, (1.6, .62, .38)), (1.08, (1.5, 1.7, 1.6))): flatbasket((x, .60, 0), .50, A(c))
    flatbasket((-.6, .02, 1.35), .66, A((1.6, 1.85, 1.9))); flatbasket((.85, .02, 1.45), .60, A((1.5, 1.7, 1.6))); flatbasket((2.05, .52, .2), .62, None, rot(0, .3, 1.25)); jar((-1.7, 0, 1.0), .42)
@model('cart')      # ox cart, two big wheels, tipped on its shafts
def cart():
    M = rot(0, 0, .16); T = lambda *p: M @ A(p, float) + A((0, .05, 0)); w = A((.95, .88, .78)); [box(T(-.1, .92, -.52 + i * .21), (1.15, .022, .10), WOOD, w * rr(.8, 1.1), M, .9) for i in range(6)]
    for s in (-1, 1):
        pole(T(-1.35, .84, s * .50), T(3.1, .80, s * .42), .05, WOOD, w * .9); [pole(T(-1.1 + i * .5, .90, s * .60), T(-1.12 + i * .5, 1.5, s * .72), .022, sides=4, seg=1) for i in range(5)]; pole(T(-1.3, 1.45, s * .72), T(1.1, 1.45, s * .72), .025, sides=5); c = T(0, .80, s * .88) * (1, 0, 1) + (0, .78, 0); n = 18; P = [c + (math.cos(i / n * 6.2832) * .74, math.sin(i / n * 6.2832) * .74, 0) for i in range(n + 1)]
        V = [c + ((.80 if o else .68) * math.cos(i / n * 6.2832), (.80 if o else .68) * math.sin(i / n * 6.2832), zz * .04) for i in range(n + 1) for o, zz in ((1, 1), (0, 1), (0, -1), (1, -1), (1, 1))]; add(V, gridF(5, n + 1), [(k * .08, i / n * 4) for i in range(n + 1) for k in range(5)], WOOD, w * .85); lathe([(0, -.12), (.10, -.12), (.12, 0), (.10, .12), (0, .12)], c, 8, WOOD, w * .7, M=rot(math.pi / 2)); [pole(c, c + (math.cos(a) * .70, math.sin(a) * .70, 0), .026, WOOD, w * rr(.8, 1), sides=4, seg=1) for a in np.arange(10) * .6283]
    pole(T(0, .78, -1.0), T(0, .78, 1.0), .045, WOOD, w * .7); pole(T(3.0, .80, -.75), T(3.0, .80, .75), .05, WOOD, w); sackpile(T(-.35, .93, 0), (3, 2), 1.57)
@model('haystack')      # straw built up round a pole
def haystack():
    pts = [(1.55, -.15), (1.72, .35), (1.78, .85), (1.62, 1.45), (1.30, 2.05), (.82, 2.65), (.34, 3.05), (.07, 3.2)]; lathe(pts, (0, 0, 0), 16, THATCH, (1.12, 1.06, .92), wob=.13, tile=1.05); pole((0, 2.6, 0), (.04, 3.95, .03), .045, sides=5); r = lambda y: float(np.interp(y, [p[1] for p in pts], [p[0] for p in pts]))
    for y in (.75, 1.25, 1.8, 2.35, 2.85, 3.18):
        n = max(5, int(r(y) * 6.28 / .75)); [(lambda a: strip(A((math.cos(a) * r(y), y, math.sin(a) * r(y))) * 1., (math.cos(a) * (r(y - .6) - r(y)), -.62, math.sin(a) * (r(y - .6) - r(y))), (-math.sin(a), 0, math.cos(a)), (math.cos(a), .35, math.sin(a)), .78, r(y) * 6.28 / n * 1.35, FRINGE, straw(1.12) * (1.05, 1, .9), (.0, .07, .11), fine=i % 2 == 1))((i + rr(-.2, .2)) / n * 6.283) for i in range(n)]
@model('trellis')      # gourds grown over a bamboo frame
def trellis():
    W, D = 3.4, 2.4
    for x in (-1, 0, 1): [pole((x * W / 2, -.1, z * D / 2), (x * W / 2, 1.85, z * D / 2), .036, sides=5) for z in (-1, 1)]; pole((x * W / 2, 1.8, -D / 2 - .2), (x * W / 2, 1.8, D / 2 + .2), .03, sides=5)
    for i in range(6): z = -D / 2 + i * D / 5; pole((-W / 2 - .2, 1.86, z), (W / 2 + .2, 1.86, z), .02, sides=4)
    for _ in range(26): a = rr(0, 6.28); x, z = rr(-W / 2, W / 2), rr(-D / 2, D / 2); frond((x, 1.95 + rr(0, .1), z), (math.cos(a), 0, math.sin(a)), rr(.8, 1.2), A((.42, .74, .28)) * (1, rr(.85, 1.1), 1), (0, 1, 0), .55, .16)
    for _ in range(9): a = R.integers(4); x, z = ((rr(-1.6, 1.6), D / 2), (rr(-1.6, 1.6), -D / 2), (W / 2, rr(-1, 1)), (-W / 2, rr(-1, 1)))[a]; strip((x, 1.95, z), (0, -1, 0), (1, 0, 0) if a < 2 else (0, 0, 1), (0, .2, 1) if a == 0 else (0, .2, -1) if a == 1 else (1, .2, 0) if a == 2 else (-1, .2, 0), rr(.6, 1.2), .8, PALM, A((.42, .74, .28)) * rr(.7, 1.1), (0, .05, .03))
    for _ in range(5): lathe([(0, -.42), (.07, -.38), (.085, -.22), (.05, -.05), (0, 0)], (rr(-1.4, 1.4), 1.78, rr(-1, 1)), 7, PLAIN, (.55, .72, .36))
@model('cache')      # what the camp is for: rice, rounds and mortar bombs under a leaf sheet
def cache():
    sackpile((-1.25, .1, 0), (3, 3, 2), .1); sackpile((-1.25, .1, -.75), (3, 2), .05); [pole((-2.0, .04, z), (2.1, .04, z), .05, WOOD, (.8, .75, .65), sides=5) for z in (-.8, -.1, .5)]
    for i, (x, y, z, a) in enumerate(((.55, .26, -.45, .05), (.60, .26, .15, -.04), (1.45, .26, -.40, .1), (.58, .60, -.15, .3), (1.5, .26, .25, -.1))): box((x, y, z), (.42, .16, .22), WOOD, A((.60, .66, .42)) * rr(.8, 1.15), rot(0, a), .8); [box(A((x, y, z)) + rot(0, a) @ A((s * .26, 0, 0)), (.028, .172, .232), WOOD, (.50, .52, .36), rot(0, a), .8, fine=True) for s in (-1, 1)]
    for i in range(4): c = A((1.9, .16, -.75 + i * .15)); lathe([(0, -.33), (.045, -.24), (.05, .05), (.03, .18), (.045, .22), (.045, .32), (0, .32)], c, 7, PLAIN, (.30, .33, .22), M=rot(0, 0, math.pi / 2))
    for x in (-2.1, 2.2): [pole((x, -.1, z), (x, 1.75 - .5 * (z < 0), z), .04) for z in (-1.1, .9)]
    a = slope((2.5, 1.18, -1.5), (-2.4, 1.18, -1.5), (-2.4, 1.86, 1.2), (2.5, 1.86, 1.2), .07, leaf=PALM, tone=.85, shag=1.5, sag=.12); netting([a], 9)

# Everything in the camps, taken from Army film of the hamlets round Tuy Hoa, Quang Ngai, Ben Cat and Cu Chi (see README.md). Read by pack.py
import kit; from kit import *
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
    if fill is not None: lathe([(r * .84, .02), (r * .6, .05), (0, .062)], p, 12, PLAIN, fill, M=M, wob=.02, tile=.35)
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
        for z in (-1, 1): pole((x * W / 2, -.1, z * D / 2), (x * W / 2, F, z * D / 2), .085, WOOD, A((.9, .84, .76)) * rr(.8, 1.1), sides=7); lathe([(.26, F - .22), (.06, F - .10)], (x * W / 2, 0, z * D / 2), 9, PLAIN, (.27, .20, .145))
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

@model('ruin')      # what is left after a strike: posts, two walls melting back into the ground, the roof come down in pieces
def ruin():
    W, D = 6.8, 4.2; n = 13; V = []
    for j in range(n):
        for i in range(n): x, z = (i / (n - 1) - .5) * (W + 2), (j / (n - 1) - .5) * (D + 2); e = min(1, 2.2 * min(1 - abs(x) / (W / 2 + 1), 1 - abs(z) / (D / 2 + 1))); V.append((x + rr(-.15, .15) * e, -.12 + e * (.20 + .10 * float(noise3(A((x, 0, z)), .9))), z + rr(-.15, .15) * e))
    V = A(V); add(V, gridF(n, n, True), V[:, [0, 2]] / 1.4, EARTH, [CH * 1.6 * (1 - k) + A((.42, .40, .38)) * k for k in (.5 + .5 * noise3(V, 1.3))[:, None]], stay=True); mt = A((.55, .47, .40)); top = lambda s0, h, w: (lambda s: max(.28, h * (1 - (s / w) ** 1.6) + .34 * float(noise3(A((s * .85, s0, 0))))))
    wall((-W / 2, D / 2), (-W / 2, -D / 2), 0, 1.6, MUD, (), mt, .24, .30, .05, 1.7, top(3, 1.55, D * 1.05)); wall((-W / 2, -D / 2), (W / 2, -D / 2), 0, 1.6, MUD, [(2.6, 3.4, .75, 2)], mt * .85, .24, .30, .05, 1.7, top(9, 1.7, W * 1.02)); wall((W / 2, -D / 2), (W / 2, D / 2), 0, 1.0, MUD, (), mt * .7, .26, .30, .06, 1.7, top(15, .62, D))
    for x, z, r in ((-3.1, 1.4, .8), (-3.0, -.3, .6), (-1.2, -1.75, .9), (1.4, -1.8, .8), (3.0, -.9, .7), (2.9, 1.3, .6), (-3.8, .6, .6), (.2, -2.6, .7)): lathe([(r, -.06), (r * .72, .13), (r * .36, .25), (0, .29)], (x, .04, z), 9, EARTH, A((.62, .52, .44)) * rr(.7, 1.1), wob=.12, stay=True)      # what has washed off them
    for _ in range(16): box((rr(-3.6, 3.4), .12, rr(-2.6, 2.2)), (rr(.10, .22), rr(.06, .11), rr(.08, .16)), MUD, mt * rr(.6, 1.1), rot(rr(-.4, .4), rr(0, 3), rr(-.4, .4)), 1.7)
    for x in np.linspace(-W / 2, W / 2, 5):
        for z in (-D / 2, 0, D / 2):
            if R.random() < .75: h = rr(.5, 2.7); pole((x, -.1, z), (x + rr(-.25, .25), h, z + rr(-.25, .25)), .065, WOOD, CH * rr(.8, 1.7), sides=6, seg=2, taper=.6)
    for _ in range(16): x, z, a = rr(-3, 3.2), rr(-2, 2), rr(0, 6.28); L = rr(1.2, 3.2); y = rr(.1, .3); pole((x, y, z), (x + math.cos(a) * L, y + rr(-.05, .9), z + math.sin(a) * L), rr(.03, .06), WOOD, CH * rr(.8, 2), sides=5)
    for (x, z, w, l, a, y, k) in ((1.9, 1.5, 2.2, 1.9, .25, .75, .22), (-.6, .7, 1.6, 1.5, -.5, .55, .15), (2.3, -.9, 1.9, 1.5, 2.7, .8, .13), (-1.9, -.7, 1.5, 1.7, 1.9, .5, .17)):      # the roof, in four burnt rags
        c, s_ = math.cos(a), math.sin(a); P = lambda u, v, h: (x + u * c + v * s_, h, z - u * s_ + v * c); slope(P(-w / 2 - rr(0, .4), l / 2, .10), P(w / 2, l / 2 + rr(-.3, .3), .14), P(w / 2 - rr(.1, .5), -l / 2, y * rr(.7, 1)), P(-w / 2 + rr(.1, .5), -l / 2, y), .07, tone=k, shag=2.2, sag=.30, eave=.2)
    jar((-2.6, .1, 1.4), .55, (.35, .25, .2)); jar((-2.0, .1, 1.7), .4, (.3, .22, .18))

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

@model('bunker')      # logs under a yard of earth, dug in so that little shows: one slit at knee height, log ends, cut branches
def bunker():
    n, m = 23, 21; X, Z = 3.5, 3.1; V = []; rough = lambda x, z: .15 * float(noise3(A((x, 0, z)), 1.2)) + .07 * float(noise3(A((x, 7, z)), 3.1))
    def Y(x, z, roof=False):
        r = math.hypot(x / X, z / Z) * (1 + .16 * float(noise3(A((x / X * 1.4, 3, z / Z * 1.4)), 1.))); k = max(0, 1 - r ** 2.4); front = 1 / (1 + math.exp(-(1.10 - z - .10 * math.sin(x * 3)) * 9)); keep = 1 if roof else max(front, min(1, max(0, (abs(x) - .92) * 2.6))); return 1.02 * k ** .6 * keep + rough(x, z) * min(1, k * 3) * (1 if roof else keep) - .22 * (k <= 0) - .06
    for j in range(m):
        for i in range(n): x, z = (i / (n - 1) * 2 - 1) * X, (j / (m - 1) * 2 - 1) * Z; V.append((x, Y(x, z), z))
    weed = lambda V: np.clip(noise3(V, .8) * 1.6 + .75, 0, 1)[:, None]; shade = lambda V: A((.98, .95, .9)) * (1 - weed(V)) + A((.50, .78, .42)) * weed(V)
    V = A(V); add(V, gridF(n, m, True), V[:, [0, 2]] / 1.3, EARTH, shade(V), stay=True); n, m = 13, 9; V = []      # the same earth carried on over the logs
    for j in range(m):
        for i in range(n): u, w = i / (n - 1) * 2 - 1, j / (m - 1); x, z = u * 1.75, .45 + w * 1.02 + .05 * math.sin(u * 7); V.append((x, max(.93 + .02 * (1 - w), Y(x, min(z, 1.15), True) + .05) * (1 if w < 1 else 1) - (.13 if w == 1 else 0), z))
    V = A(V); add(V, gridF(n, m, True), V[:, [0, 2]] / 1.3, EARTH, shade(V), stay=True)
    for i in range(8): pole((-1.35 + i * .385, .84 + rr(-.02, .02), 1.50 + rr(.06, .16)), (-1.35 + i * .385, .86, .2), .085, WOOD, A((.9, .84, .74)) * rr(.7, 1.05), sides=7)      # roof logs, a hand's breadth showing
    pole((-1.5, .69, 1.36), (1.5, .70, 1.36), .085, WOOD, A((.8, .75, .66)), sides=7); [pole((x, -.1, 1.34), (x, .66, 1.34), .08, WOOD, (.7, .65, .58), sides=6) for x in (-.88, .88)]
    add([(-1.25, -.05, 1.20), (1.25, -.05, 1.20), (1.25, .84, 1.20), (-1.25, .84, 1.20)], [(0, 1, 2), (0, 2, 3)], [(0, 0), (2, 0), (2, 1), (0, 1)], PLAIN, (.03, .027, .024), stay=True); bags([(-1.15, 1.55), (-.5, 1.50), (.5, 1.50), (1.15, 1.55)], 2, 0)
    top = lambda x, z: max(Y(x, z, True), .93 if abs(x) < 1.7 and .4 < z < 1.4 else -1)
    for _ in range(12):      # cut branches, lying as the ground lies under them
        a, L = rr(0, 6.28), rr(1.0, 1.5); x, z = rr(-1.7, 1.7), rr(-1.5, .9); q = (x + math.cos(a) * L * .8, z + math.sin(a) * L * .8); q = q if q[1] < 1.35 else (q[0], 1.35); p0, p1 = A((x, top(x, z) + .05, z)), A((q[0], top(*q) + .03, q[1])); d = p1 - p0; s = norm(np.cross(d, (0, 1, 0))); frond(p0, d, L, (.50, .74, .34), np.cross(s, norm(d)), .46, .05)
    for _ in range(26): a, q = rr(0, 6.28), rr(.35, .96); x, z = math.cos(a) * q * X * .9, math.sin(a) * q * Z * .9; (z < .9 or abs(x) > 1.6) and tuft((x, top(x, z) if z < .9 else Y(x, z), z), rr(.22, .42))
@model('parapet')      # a length of trench with a bend in it, the spoil thrown up in front and trodden down behind
def parapet():
    n, us = 25, [-1.35, -1.10, -.86, -.80, -.42, -.05, .02, .30, .62, .95, 1.30]; hs = [-.12, .10, .12, .02, .015, .02, .20, .50, .46, .20, -.14]; dark = [0, 0, .45, 1, 1, 1, .55, 0, 0, 0, 0]; V, T = [], []; bend = lambda x: .75 * abs(((x + 1.4) / 2.6) % 2 - 1)
    for u, h, k in zip(us, hs, dark):
        for i in range(n): x = (i / (n - 1) * 2 - 1) * 3.5; e = min(1, (3.5 - abs(x)) / .55 + .02); p = A((x, 0, u)); r = float(noise3(p, 1.5)); z = u + bend(x) + .10 * r * (k < .5); y = (h * (.80 + .45 * r) if h > .05 else h) * e - .10 * (e < .1); V.append((x, y, z)); g = max(0, min(1, float(noise3(p + 9, .8)) * 1.6 + .2)) * (h > .1) * (1 - k); T.append((A((1, .95, .9)) * (1 - g) + A((.52, .78, .42)) * g) * (1 - k * e) + A((.07, .058, .048)) * k * e)
    V = A(V); add(V, gridF(n, len(us), True), V[:, [0, 2]] / 1.3, EARTH, A(T), stay=True)
    for x in (-2.7, -2.1, -.4, .2, 2.2): bag((x + rr(-.1, .1), .40, .30 + bend(x)), rr(-.4, .4), tilt=rr(-.2, .2))
    for _ in range(12): x = rr(-3.2, 3.2); tuft((x, .22 * (1 - abs(x) / 3.6), rr(.7, 1.0) + bend(x)), rr(.22, .42))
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
@model('gate')      # the way into a hamlet: two posts and a beam with a scrap of thatch over it to keep the rain off
def gate():
    for s in (-1, 1): pole((s * 1.55, -.2, 0), (s * 1.55 + rr(-.04, .04), 2.55, 0), .075, WOOD, A((.88, .82, .72)), sides=7); [pole((s * 1.55, 2.0, 0), (s * 1.55, 2.42, z * .48), .03) for z in (-1, 1)]; [pole((s * 1.55, 2.44, z * .5), (0, 2.44, z * .5), .03, seg=2) for z in (-1, 1)]
    pole((-1.65, 2.50, 0), (1.65, 2.54, 0), .06, seg=3); [lash((s * 1.55, 2.50, 0), (0, 1, 0), .10, .14) for s in (-1, 1)]
    a = slope((-1.85, 2.36, .72), (1.85, 2.38, .72), (1.75, 2.98, 0), (-1.75, 2.96, 0), .08, shag=1.5, tone=.9, sag=.08, eave=.22); slope((1.85, 2.38, -.72), (-1.85, 2.36, -.72), (-1.75, 2.96, 0), (1.75, 2.98, 0), .08, shag=1.5, tone=.9, sag=.08, eave=.22); ridge((-1.80, 3.03, 0), (1.80, 3.05, 0), .08, .9, sticks=False)
    M = rot(0, -1.25); o = A((1.5, 0, .05)); T = lambda *p: M @ A(p) + o
    for y in (.25, 1.05): pole(T(0, y, 0), T(-2.4, y - .05, 0), .030, sides=5)
    for i in range(12): x = -.1 - i * .2; pole(T(x, .1, .03 * (-1) ** i), T(x + rr(-.05, .05), rr(1.1, 1.4), .03 * (-1) ** i), .020, sides=4, seg=1)
@model('hurdle')      # the way into a post: a pole on trestles with sharpened stakes through it, dragged aside
def hurdle():
    for s in (-1, 1): pole((s * 1.75, -.2, 0), (s * 1.75, 1.5, 0), .07, WOOD, A((.85, .8, .7)), sides=7)
    M = rot(0, .55); T = lambda *p: M @ A(p) + A((.7, 0, .5)); pole(T(-1.6, .62, 0), T(1.6, .66, 0), .055, seg=3)
    for i in range(15): x = -1.5 + i * .214; a = (-1) ** i * rr(.55, .85); d = A((rr(-.1, .1), math.cos(a), math.sin(a))); stake(T(*(A((x, .64, 0)) - d * .74)), T(*(A((x, .64, 0)) + d * rr(.65, .85))), .024, 4)

@model('well')      # a low laterite ring and a sweep: a long pole on a fork, weighted at the butt, that lifts the bucket
def well():
    lathe([(1.0, -.1), (.92, .05), (.74, .10), (.72, .52), (.68, .58), (.55, .58), (.52, .48), (.52, .05)], (0, 0, 0), 14, PLAIN, (.50, .385, .30), wob=.06, tile=.9); lathe([(.53, .20), (0, .20)], (0, 0, 0), 12, PLAIN, (.03, .045, .05))
    pole((-1.9, -.2, -.9), (-1.9, 1.75, -.9), .065, WOOD, A((.85, .8, .7)), sides=7); [pole((-1.9, 1.6, -.9), (-1.9 + s * .10, 2.0, -.9 - s * .16), .04, WOOD, (.85, .8, .7), sides=5) for s in (-1, 1)]
    a, b = A((-3.5, .95, -1.66)), A((.05, 2.95, .02)); pole(a, b, .06, seg=4, taper=.45, bend=.02); bag(a + (.1, -.10, .05), .4, (.20, .15, .17), (.45, .40, .36)); pole(b, (.05, .90, .02), .010, CLOTH, (.55, .47, .33), sides=4, seg=1); lathe([(.10, .62), (.14, .90), (.125, .89), (.09, .66)], (.05, 0, .02), 9, WOOD, (.9, .85, .75))
    jar((1.25, 0, .5), .5); lathe([(.14, 0), (.19, .30), (.17, .29), (.12, .04)], (-.9, 0, 1.0), 10, WOOD, (.95, .9, .8))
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
    for x, c in ((-1.0, (.95, .85, .55)), (.05, (.65, .12, .06)), (1.08, (.88, .77, .48))): flatbasket((x, .60, 0), .50, A(c))
    flatbasket((-.6, .02, 1.35), .66, A((.98, .88, .58))); flatbasket((.85, .02, 1.45), .60, A((.90, .80, .52))); flatbasket((2.05, .52, .2), .62, None, rot(0, .3, 1.25)); jar((-1.7, 0, 1.0), .42)
@model('cart')      # ox cart, two big wheels, tipped on its shafts
def cart():
    M = rot(0, 0, .16); T = lambda *p: M @ A(p, float) + A((0, .05, 0)); w = A((.95, .88, .78)); [box(T(-.1, .92, -.52 + i * .21), (1.15, .022, .10), WOOD, w * rr(.8, 1.1), M, .9) for i in range(6)]
    for s in (-1, 1):
        pole(T(-1.35, .84, s * .50), T(3.1, .80, s * .42), .05, WOOD, w * .9); [pole(T(-1.1 + i * .5, .90, s * .60), T(-1.12 + i * .5, 1.5, s * .72), .022, sides=4, seg=1) for i in range(5)]; pole(T(-1.3, 1.45, s * .72), T(1.1, 1.45, s * .72), .025, sides=5); c = T(0, .80, s * .88) * (1, 0, 1) + (0, .78, 0); n = 18; P = [c + (math.cos(i / n * 6.2832) * .74, math.sin(i / n * 6.2832) * .74, 0) for i in range(n + 1)]
        V = [c + ((.80 if o else .68) * math.cos(i / n * 6.2832), (.80 if o else .68) * math.sin(i / n * 6.2832), zz * .04) for i in range(n + 1) for o, zz in ((1, 1), (0, 1), (0, -1), (1, -1), (1, 1))]; add(V, gridF(5, n + 1), [(k * .08, i / n * 4) for i in range(n + 1) for k in range(5)], WOOD, w * .85); lathe([(0, -.12), (.10, -.12), (.12, 0), (.10, .12), (0, .12)], c, 8, WOOD, w * .7, M=rot(math.pi / 2)); [pole(c, c + (math.cos(a) * .70, math.sin(a) * .70, 0), .026, WOOD, w * rr(.8, 1), sides=4, seg=1) for a in np.arange(10) * .6283]
    pole(T(0, .78, -1.0), T(0, .78, 1.0), .045, WOOD, w * .7); pole(T(3.0, .80, -.75), T(3.0, .80, .75), .05, WOOD, w); sackpile(T(-.35, .93, 0), (3, 2), 1.57)
# straw stacks: straw laid round a tall pole and combed downward, a ragged cone with the pole left standing out of the top
def stack(pts, tip, tone, lean=(.03, 0, .05), bite=None, rings=(), grey=0.):      # pts: (radius, height). bite: (which way, how wide, how deep, how high) somebody has been cutting it. rings: (tied at, length)
    M = rot(*lean); ys, rs = [q[1] for q in pts], [q[0] for q in pts]; tt = A((1, 1 - .03 * grey, 1 - .10 * grey))
    cut = lambda a, y: 0. if bite is None else max(0., 1 - abs((a - bite[0] + math.pi) % (2 * math.pi) - math.pi) / bite[1]) ** .5 * min(1., max(0., (bite[3] - y) / .35)); r = lambda a, y: float(np.interp(y, ys, rs)) * (1 - (bite[2] if bite else 0) * cut(a, y)); at = lambda a, y, g=0.: A((math.cos(a) * (r(a, y) + g), y, math.sin(a) * (r(a, y) + g)))
    lathe(pts, (0, 0, 0), 14, THATCH, A((.80, .74, .64)) * tone * tt, wob=.13, tile=1.05); q = kit.PARTS[-1]; V = q['V']; k = A([cut(math.atan2(v[2], v[0]), v[1]) for v in V]); V[:, [0, 2]] *= (1 - (bite[2] if bite else 0) * k)[:, None]; q['T'] *= (1 - .34 * k)[:, None]; q['V'] = V @ M.T; q['N'] = q['N'] @ M.T
    top = pts[-1][1]; pole(M @ A((0, top - .8, 0)), M @ A((rr(-.05, .05), tip, rr(-.05, .05))), .048, sides=5, tint=bam(.9)); lash(M @ A((0, top + .02, 0)), M @ A((0, 1, 0)), .085, .16)
    for j, (y, l) in enumerate(rings):
        n = max(6, round(2 * math.pi * r(9, y - l * .6) / .80))
        for i in range(n):
            a = (i + rr(-.25, .25) + .5 * (j % 2)) / n * 6.283; h = y + rr(-.12, .12); L = l * rr(.85, 1.25); low = max(h - L, -.02); c = cut(a, h - L * .5)
            if c > .35 and h < bite[3] + .15: continue
            p, e = at(a, h, .02), at(a, low); s = A((-math.sin(a), 0, math.cos(a))); out = norm(np.cross(s, p - e)); out = out if out @ A((math.cos(a), 0, math.sin(a))) > 0 else -out
            strip(M @ p, M @ (e - p + s * rr(-.10, .10)), M @ s, M @ out, L, 2 * math.pi * max(r(a, h - L * .6), .25) / n * rr(1.15, 1.5), FRINGE, straw(tone * rr(.90, 1.06)) * tt, (.0, .05 + rr(0, .03), .06 + rr(0, .12)), droop=.03, fine=j < 3 and i % 3 == 2)
def dropped(n, a0, da, q0, q1, tone):      # pulled out and left lying
    for _ in range(n): a = a0 + rr(-da, da); q = rr(q0, q1); strip((math.cos(a) * q, .07, math.sin(a) * q), (rr(-1, 1), 0, rr(-1, 1)), (rr(-1, 1), 0, rr(-1, 1)), (0, 1, 0), rr(.5, .8), .6, FRINGE, straw(tone), (.02, .07, .02), fine=True)
@model('haystack')      # this season's
def haystack(): stack([(1.50, -.15), (1.64, .30), (1.65, .80), (1.56, 1.35), (1.40, 1.90), (1.17, 2.45), (.88, 2.95), (.55, 3.42), (.26, 3.82), (.07, 4.10)], 4.95, 1.02, rings=((.72, .80), (1.38, .95), (2.05, 1.0), (2.70, 1.0), (3.30, .95), (3.92, .85))); dropped(4, 2, 3, 1.7, 2.1, .85)
@model('haystack2')      # half used: straw is cut from one side as the buffalo needs it
def haystack2(): stack([(1.40, -.15), (1.55, .30), (1.58, .85), (1.50, 1.40), (1.33, 1.95), (1.06, 2.45), (.74, 2.88), (.40, 3.22), (.08, 3.48)], 4.75, .97, (-.03, 0, .09), (1.1, 1.15, .46, 1.75), ((.72, .80), (1.38, .95), (2.05, 1.0), (2.70, .95), (3.32, .85)), .4); dropped(8, 1.1, .7, 1.0, 2.0, .85)
@model('haystack3')      # last year's, gone grey and slumped down its pole
def haystack3(): stack([(1.72, -.15), (1.84, .22), (1.72, .65), (1.48, 1.10), (1.16, 1.52), (.80, 1.90), (.42, 2.22), (.09, 2.44)], 4.05, .86, (.05, 0, -.11), None, ((.62, .75), (1.12, .90), (1.62, .95), (2.30, .95)), 1.); dropped(3, 4, 1, 1.7, 2.2, .7)
@one
def clump(c, n, r=.30):
    for _ in range(n):
        o = norm(A((rr(-1, 1), rr(.5, 1.6), rr(-1, 1)))); u = norm(np.cross(o, (rr(-1, 1), rr(-1, 1), rr(-1, 1)))); v = np.cross(o, u); p = c + A((rr(-r, r), rr(-.10, .14), rr(-r, r))); k = rr(.10, .17); t = A((.40, .47, .13)) * rr(.55, 1.15); add([p - u * k, p + v * k * .85 - o * .03, p + u * k * 1.1 - o * .05, p - v * k * .85 - o * .03], [(0, 1, 2), (0, 2, 3)], [(0, .5), (.5, 1), (1, .5), (.5, 0)], PLAIN, t, np.repeat([o], 4, 0), loose=True)
@model('trellis')      # gourds grown over a bamboo frame
def trellis():
    W, D = 3.4, 2.4
    for x in (-1, 0, 1): [pole((x * W / 2, -.1, z * D / 2), (x * W / 2, 1.85, z * D / 2), .036, sides=5) for z in (-1, 1)]; pole((x * W / 2, 1.8, -D / 2 - .2), (x * W / 2, 1.8, D / 2 + .2), .03, sides=5)
    for i in range(6): z = -D / 2 + i * D / 5; pole((-W / 2 - .2, 1.86, z), (W / 2 + .2, 1.86, z), .02, sides=4)
    for _ in range(44):      # vines: broad leaves in clumps, the frame showing between them
        side = R.random() < .35; x, z = rr(-W / 2, W / 2), rr(-D / 2, D / 2)
        if noise3(A((x, 0, z)), 1.3) < -.22: continue
        c = A((x, 1.93, z)) if not side else A(((x, rr(.9, 1.8), math.copysign(D / 2, z)) if R.random() < .6 else (math.copysign(W / 2, x), rr(.9, 1.8), z))); clump(c, 9)
    for _ in range(5): lathe([(0, -.42), (.07, -.38), (.085, -.22), (.05, -.05), (0, 0)], (rr(-1.4, 1.4), 1.78, rr(-1, 1)), 7, PLAIN, (.55, .72, .36))
@model('cache')      # what the camp is for: rice, rounds and mortar bombs under a leaf sheet
def cache():
    sackpile((-1.25, .1, 0), (3, 3, 2), .1); sackpile((-1.25, .1, -.75), (3, 2), .05); [pole((-2.0, .04, z), (2.1, .04, z), .05, WOOD, (.8, .75, .65), sides=5) for z in (-.8, -.1, .5)]
    for i, (x, y, z, a) in enumerate(((.55, .26, -.45, .05), (.60, .26, .15, -.04), (1.45, .26, -.40, .1), (.58, .60, -.15, .3), (1.5, .26, .25, -.1))): box((x, y, z), (.42, .16, .22), WOOD, A((.60, .66, .42)) * rr(.8, 1.15), rot(0, a), .8); [box(A((x, y, z)) + rot(0, a) @ A((s * .26, 0, 0)), (.028, .172, .232), WOOD, (.50, .52, .36), rot(0, a), .8, fine=True) for s in (-1, 1)]
    for i in range(4): c = A((1.9, .16, -.75 + i * .15)); lathe([(0, -.33), (.045, -.24), (.05, .05), (.03, .18), (.045, .22), (.045, .32), (0, .32)], c, 7, PLAIN, (.30, .33, .22), M=rot(0, 0, math.pi / 2))
    for x in (-2.1, 2.2): [pole((x, -.1, z), (x, 1.75 - .5 * (z < 0), z), .04) for z in (-1.1, .9)]
    a = slope((2.5, 1.18, -1.5), (-2.4, 1.18, -1.5), (-2.4, 1.86, 1.2), (2.5, 1.86, 1.2), .07, leaf=PALM, tone=.85, shag=1.5, sag=.12); netting([a], 9)

# ---------- stores, guns and boats: what the player is sent to blow up ----------
def ammo(c, size=(1.10, .34, .40), yaw=0., tint=(1.62, 1.46, 1.18), lid=True, mark=True, M0=None):      # a raw pine ammunition box, six loose sides, rope handles and black stencilling. c: middle of its base
    L, H, D = size; M = (np.eye(3) if M0 is None else M0) @ rot(0, yaw); P = lambda *p: M @ A(p, float) + A(c, float); t = .013; w = A(tint) * rr(.82, 1.06); ink = (.10, .095, .08); b = lambda p, h, k=1., **o: box(P(*p), h, WOOD, w * k * rr(.92, 1.06), M, .8, **o)
    @one
    def side(s):
        b((0, H / 2, s * (D / 2 - t)), (L / 2, H / 2, t)); [b((x, H / 2, s * (D / 2 + .012)), (.032, H / 2, .012), .86, fine=True) for x in (-L * .36, L * .36)]
        if mark:
            z = s * (D / 2 + .010); n = max(3, int(L * 4.5))
            for y, xs in ((H * .64, [(-L * .27 + i * L * .54 / n, L * .54 / n * .60, .032) for i in range(n)]), (H * .36, [(-L * .22, L * .20, .022), (L * .06, L * .15, .022)])):
                for x, q, h in xs: add([P(x, y - h, z), P(x + q, y - h, z), P(x + q, y + h, z), P(x, y + h, z)], [(0, 1, 2), (0, 2, 3)] if s > 0 else [(0, 2, 1), (0, 3, 2)], [(0, 0), (.1, 0), (.1, .1), (0, .1)], PLAIN, ink, np.repeat([M @ A((0, 0, s))], 4, 0), fine=y < H / 2)
    @one
    def end(s):
        b((s * (L / 2 - t), H / 2, 0), (t, H / 2, D / 2 - .02), .95); b((s * (L / 2 + .014), H * .68, 0), (.014, .035, D / 2), .84); x = s * (L / 2 + .03); tube([P(x, H * .66, -D * .25), P(x + s * .045, H * .44, -D * .08), P(x + s * .045, H * .44, D * .08), P(x, H * .66, D * .25)], .013, CLOTH, (.95, .82, .58), 4, False, .3, fine=True)
    for s in (-1, 1): side(s); end(s)
    b((0, t, 0), (L / 2 - .02, t, D / 2 - .02), .7)
    @one
    def top(): b((0, H + t, 0), (L / 2 + .012, t, D / 2 + .012), 1.06); [b((x, H + t * 3, 0), (.035, .010, D / 2), .88, fine=True) for x in (-L * .36, L * .36)]
    lid and top()
def round_(c, M, L=.62, tint=(.27, .30, .19)): lathe([(0, -.5 * L), (.040, -.5 * L), (.044, -.05 * L), (.052, .06 * L), (.050, .22 * L), (.026, .42 * L), (0, .5 * L)], c, 7, PLAIN, tint, M=M)      # one shell, brass or painted
def drape(boxes, x0, x1, z0, z1, layer=CLOTH, tint=(.60, .66, .44), nx=15, nz=13, tile=.9, lay=.035):      # a sheet thrown over what is there: it lies on every top and falls away from every edge. boxes: (x, z, half length, half depth, yaw, height)
    def h(x, z):
        o = .03
        for bx, bz, hx, hz, a, top in boxes: dx, dz = x - bx, z - bz; u, v = dx * math.cos(a) - dz * math.sin(a), dx * math.sin(a) + dz * math.cos(a); d = math.hypot(max(0, abs(u) - hx - .05), max(0, abs(v) - hz - .05)); o = max(o, top - d * 3.6)
        return o
    X, Z = np.linspace(x0, x1, nx), np.linspace(z0, z1, nz); ex, ez = (X[1] - X[0]) * .55, (Z[1] - Z[0]) * .55; H = A([[max(h(x + i * ex, z + j * ez) for i in (-1, 0, 1) for j in (-1, 0, 1)) for x in X] for z in Z]); V = A([(x + rr(-.03, .03), 0, z + rr(-.03, .03)) for z in Z for x in X]); V[:, 1] = H.ravel() + lay + .030 * noise3(V, 3.3) * (1 + 1.2 * (H.ravel() < .9 * H.max())); du = np.cumsum(np.c_[np.zeros(nz), np.hypot(np.diff(X)[None], np.diff(H, axis=1))], 1); dv = np.cumsum(np.r_[np.zeros((1, nx)), np.hypot(np.diff(Z)[:, None], np.diff(H, axis=0))], 0); steep = np.clip(np.hypot(np.gradient(H, axis=1) / (X[1] - X[0]), np.gradient(H, axis=0) / (Z[1] - Z[0])) / 2.5, 0, 1).ravel(); out = norm(V * (1, 0, 1) - A([(x0 + x1) / 2, 0, (z0 + z1) / 2])); V += out * (steep * (.055 * np.sin((V[:, 0] - V[:, 2]) * 17 + 2 * noise3(V * (1, 0, 1), 1.5)) + .03))[:, None]; GID[0] += 1; add(V, gridF(nx, nz, True), np.c_[du.ravel(), dv.ravel()] / tile, layer, A([A(tint) * (1 + .22 * float(noise3(v, 2.2))) for v in V]))
@model('crates')      # rounds and rice for a battalion: raw boxes, a faded canvas over half of them, one broken open
def crates():
    B = [(-.72, -.36, .58, .21, .04, 0), (.50, -.40, .58, .21, -.05, 0), (-.68, .12, .58, .21, -.03, 0), (-.60, -.14, .58, .21, .09, .37)]
    for x, z, _, _, a, y in B: ammo((x, y, z), (1.14, .35, .41), a)
    ammo((.62, .37, -.40), (.62, .28, .36), .25, (1.35, 1.28, .92)); drape([(x, z, hx, hz, a, y + .41) for x, z, hx, hz, a, y in B if x < 0], -1.50, .02, -.86, .74)
    ammo((.72, .0, .48), (1.14, .32, .41), .35, lid=False); M = rot(0, .35) @ rot(0, 0, math.pi / 2); [round_(A((.72, .29 + .02 * (i % 2), .48)) + rot(0, .35) @ A((.0, 0, -.13 + i * .09)), M, .80) for i in range(4)]; box((1.20, .30, .80), (.57, .013, .20), WOOD, A((1.62, 1.46, 1.18)) * .95, rot(.15, .55, .42), .8)
    round_(A((.55, .05, .98)), rot(0, .9) @ rot(0, 0, math.pi / 2), .80); sackpile((1.58, .0, -.45), (3, 2, 1), 1.45); [pole((x, .03, -.72), (x + .1, .03, .40), .035, WOOD, (.8, .74, .64), sides=4, seg=1) for x in (-1.1, -.2, .9)]
@model('crates2')      # long rocket boxes laid crosswise, a woven mat over one end, sacks against the other
def crates2():
    ammo((-.10, 0, -.42), (1.70, .28, .36), .03); ammo((-.06, 0, .06), (1.70, .28, .36), -.05); ammo((-.02, 0, .52), (1.70, .28, .36), .02); ammo((-.62, .31, .04), (1.45, .28, .36), 1.55); ammo((-.18, .31, .02), (1.45, .28, .36), 1.60); ammo((-.44, .62, .0), (1.45, .26, .36), .22)
    ammo((1.42, 0, .30), (.62, .30, .36), 1.1, (1.30, 1.25, .88)); ammo((1.36, 0, -.22), (.62, .30, .36), .75, (1.30, 1.25, .88)); ammo((1.38, .33, .02), (.62, .30, .36), 1.3, (1.38, 1.30, .92))
    drape([(-.62, .04, .72, .18, 1.55, .64), (-.44, 0, .72, .18, .22, .93), (-.18, .02, .72, .18, 1.6, .64), (-.10, .06, .85, .62, 0, .33)], -1.18, -.05, -.92, 1.02, MAT, (1.12, 1.02, .82), 10, 11, .75); sackpile((.62, .29, -.02), (2, 1), 1.5); sackpile((-1.48, 0, .25), (2, 1), 1.75)
    for i in range(3): lathe([(0, -.42), (.018, -.42), (.020, .02), (.045, .06), (.050, .20), (.018, .40), (0, .44)], (.92 + i * .10, .07, .92 + i * .02), 6, PLAIN, (.30, .33, .20), M=rot(0, .25 + i * .08) @ rot(0, 0, math.pi / 2), fine=i == 2)      # rockets laid out on the ground
OLIVE, RUST, BLUE = A((.31, .325, .19)), A((.44, .205, .10)), A((.36, .37, .35))
def drum(c, col=OLIVE, M=None, dent=None, bottom=False):      # a 200 litre drum. The lid is a piece of its own, and goes first
    M = np.eye(3) if M is None else M; c = A(c, float); ph = rr(0, 50)
    def wear(q, V):      # rust from the rims and hoops down in streaks, sun-bleached above
        a = np.arctan2(V[:, 2], V[:, 0]); y = V[:, 1]; st = noise3(np.c_[np.cos(a) * 2.2, y * .5, np.sin(a) * 2.2] + ph, 1.6); sp = noise3(V * (1, 1.4, 1) + ph, 6.); e = np.minimum(np.abs(y - .88), np.minimum(np.abs(y - .30), np.abs(y - .58))); k = np.clip(.05 + st * .95 + sp * .45 + .42 * np.clip(1 - e / .05, 0, 1) - .10, 0, 1)[:, None]; k = k * k * (3 - 2 * k); q['T'] = (col * (1 + .16 * st[:, None]) * (1 - k) + RUST * (.75 + .5 * np.abs(sp))[:, None] * k)
    @one
    def body():
        pts = [(.270, .02), (.288, .0), (.290, .03), (.279, .055), (.279, .265), (.294, .30), (.279, .335), (.279, .545), (.294, .58), (.279, .615), (.279, .82), (.290, .85), (.289, .88), (.270, .88), (.267, .85)]; lathe(([(0, .02)] if bottom else []) + pts, (0, 0, 0), 12, PLAIN, (1, 1, 1), tile=.6); q = kit.PARTS[-1]; V = q['V']; wear(q, V)
        for a, y, d in dent or (): k = np.clip(1 - np.hypot((((np.arctan2(V[:, 2], V[:, 0]) - a) + np.pi) % (2 * np.pi) - np.pi) * .28, V[:, 1] - y) / .24, 0, 1); V[:, [0, 2]] *= (1 - d * k * k * (3 - 2 * k))[:, None]
        q['N'] = q['N'] @ M.T; q['V'] = V @ M.T + c
    @one
    def lid():
        lathe([(.268, .852), (.12, .858), (0, .858)], (0, 0, 0), 12, PLAIN, (1, 1, 1), tile=.6); q = kit.PARTS[-1]; wear(q, q['V']); q['T'] = q['T'] * .92; q['V'] = q['V'] @ M.T + c; q['N'] = q['N'] @ M.T
        for x, z, r in ((.17, .05, .034), (-.18, -.04, .022)): lathe([(r, 0), (r, .022), (0, .024)], M @ A((x, .857, z)) + c, 6, PLAIN, (.42, .36, .27), M=M, fine=True)
    body(); lid()
LIE = lambda yaw: rot(0, yaw) @ rot(0, 0, math.pi / 2)
def stain(x, z, r): lathe([(r, -.05), (r * .8, .022), (r * .4, .034), (0, .036)], (x, 0, z), 11, PLAIN, (.105, .085, .066), (1, .72), .10, stay=True)      # where fuel has been slopped about
@model('drums')
def drums():
    for x, z, c, d in ((-.42, -.30, OLIVE, ((2.2, .45, .16),)), (.20, -.36, OLIVE, None), (-.14, .26, RUST, ((1.4, .7, .14),)), (.80, -.10, BLUE, None), (.48, .30, OLIVE, ((.9, .44, .20),))): drum((x, 0, z), c * rr(.85, 1.12), rot(rr(-.02, .02), rr(0, 6), rr(-.02, .02)), d)
    stain(-.62, .92, .62); drum((-.20, .285, 1.02), RUST * 1.05, LIE(.35), ((1.2, .5, .12),), True); drum((.98, 0, .62), OLIVE * .9, rot(0, 2, 0), None)
@model('drums2')      # the filling place: a hand pump in one, jerrycans round it
def drums2():
    for x, z, c, d in ((-.60, -.20, OLIVE, None), (.02, -.28, BLUE, ((1.5, .4, .15),)), (.62, -.22, OLIVE, ((1.2, .7, .12),))): drum((x, 0, z), c * rr(.85, 1.12), rot(0, rr(0, 6)), d)
    pole((.02, .8, -.12), (.02, 1.28, -.12), .022, PLAIN, (.30, .27, .22), sides=5, seg=1); tube([(.02, 1.18, -.12), (.02, 1.20, .12), (.03, 1.02, .22), (.05, .55, .34)], .016, PLAIN, (.12, .11, .10), 5); pole((-.16, 1.34, -.12), (.22, 1.24, -.12), .014, PLAIN, (.35, .28, .20), sides=4, seg=1); stain(.10, .55, .66)
    @one
    def can(x, z, a, c, M=None): M = rot(0, a) if M is None else M; o = A((x, 0, z)); box(o + M @ A((0, .20, 0)), (.165, .20, .070), PLAIN, c, M, .5); box(o + M @ A((0, .435, 0)), (.10, .012, .020), PLAIN, c * .8, M, .5); [box(o + M @ A((sx * .09, .415, 0)), (.012, .02, .018), PLAIN, c * .8, M, .5, fine=True) for sx in (-1, 1)]; lathe([(.030, .40), (.030, .455), (0, .46)], o, 6, PLAIN, c * .7, M=M @ rot(0, 0, -.25), fine=True)
    can(.18, .42, .2, OLIVE * 1.1); can(-.30, .52, 1.1, OLIVE * .9); can(-.62, .40, .5, RUST * .9); can(.62, .55, 2.4, OLIVE); drum((1.16, .285, .42), OLIVE * .95, LIE(1.35), ((2., .4, .16),), True); drum((-1.18, 0, .10), RUST, rot(0, 1), ((0., .5, .14),))
@model('drums3')      # rolled up on two logs to keep them out of the wet
def drums3():
    for z in (-.34, .34): pole((-1.25, .07, z), (1.30, .07, z), .075, WOOD, (.85, .78, .68), sides=6)
    for i, c in enumerate((OLIVE, OLIVE * .85, RUST)): drum((-.86 + i * .60, .425, -.42 + rr(-.04, .04)), c, rot(0, rr(-.04, .04)) @ rot(math.pi / 2), ((rr(0, 6), .45, .13),), True)
    drum((-.55, .93, -.43), BLUE, rot(math.pi / 2), None, True); [box((x, .16, z), (.10, .06, .05), WOOD, (.9, .8, .7), rot(0, .2)) for x in (-1.24, .66) for z in (-.34, .34)]; drum((1.12, 0, -.10), OLIVE * 1.1, rot(0, 4), ((1.2, .6, .14),)); drum((1.22, 0, .56), RUST * .9, rot(0, 2)); stain(-.2, .72, .55)

@model('pit', ground=-.45)      # a heavy gun's nest: earth thrown up in a ring and trodden flat inside, bags along the top, fresh branches on the bank
def pit():
    n = 40; rows = [(.01, .025, 1), (.75, .02, 1), (1.40, .03, 1), (1.62, .10, 1), (1.76, .44, .8), (1.98, .53, .5), (2.30, .50, .3), (2.70, .30, 0), (3.10, .06, 0), (3.50, -.40, 0)]; V, T = [], []; gate = lambda a: min(1., max(0., (abs((a + math.pi) % (2 * math.pi) - math.pi) - .13) / .20))      # the way in is towards +x
    for j, (r, h, bare) in enumerate(rows):
        for i in range(n + 1): a = i % n / n * 2 * math.pi; e = gate(a); d = A((math.cos(a), 0, math.sin(a))); w = float(noise3(d * r + (0, 3, 0), 1.3)); q = r + (.13 * w if j > 3 else 0); y = h if h < .05 else (.05 + (h - .05) * e) * (1 + .30 * w); V.append(d * q + (0, y + .015 * float(noise3(d * r, 5.)), 0)); g = max(0, min(1, float(noise3(d * r + 9, .9)) * 1.6 + .45)) * (1 - bare); T.append(A((1.35, 1.2, 1.08)) * (.72 if j < 3 else 1) * (1 - g) + A((1.05, 1.42, .66)) * g)
    V = A(V); add(V, gridF(n + 1, len(rows)), V[:, [0, 2]] / 1.3, EARTH, A(T), stay=True)
    ring = lambda r, a0, a1, m=28: [(math.cos(a) * r, math.sin(a) * r) for a in np.linspace(a0, a1, m)]; bags(ring(1.98, .36, 2 * math.pi - .36), 2, .47, .02); bags(ring(1.96, 1.2, 2.6, 8), 1, .80, 0); bags(ring(1.96, 4.2, 5.0, 5), 1, .80, 0)
    for a in (.33, -.33): [bag((math.cos(a) * r, .10 + .16 * k, math.sin(a) * r), -a + rr(-.1, .1), tilt=rr(-.1, .1)) for k, r in ((0, 1.95), (0, 2.42), (1, 2.05))]      # shoring up either side of the way in
    for i in range(11): a = .75 + i * .47 + rr(-.12, .12); d = A((math.cos(a), 0, math.sin(a))); s = A((-d[2], 0, d[0])); frond(d * 2.12 + (0, .66 if i % 3 else .92, 0), d * .9 + (0, -.36, 0) + s * rr(-.7, .7), rr(1.1, 1.45), (.50, .74, .34), d * .4 + (0, 1, 0), .46, .10, 2)
    for _ in range(34): a = rr(.4, 5.9); q = rr(2.4, 3.3); tuft((math.cos(a) * q, float(np.interp(q, [r[0] for r in rows], [r[1] for r in rows])), math.sin(a) * q), rr(.24, .42))
    ammo((-1.12, .03, .72), (.62, .28, .34), .9, (1.35, 1.28, .92)); ammo((-1.02, .34, .78), (.62, .28, .34), 1.1, (1.35, 1.28, .92)); ammo((.30, .03, 1.28), (.62, .28, .34), .15, (1.35, 1.28, .92), lid=False); tube([(.12, .33, 1.24), (.30, .38, 1.28), (.52, .36, 1.22), (.66, .16, 1.10), (.62, .05, .92)], .032, PLAIN, (.55, .42, .18), 5)      # a belt pulled out of its box
    for _ in range(18): a, q = rr(0, 6.28), rr(.35, 1.2); p = A((math.cos(a) * q, .045, math.sin(a) * q)); d = norm(A((rr(-1, 1), 0, rr(-1, 1)))); tube([p, p + d * .11], .014, PLAIN, (.62, .46, .18), 4, False, fine=True)      # spent brass
GH = 1.42      # how high the gun swings on its stand
IRON = A((.165, .17, .175)); GUNGREEN = A((.27, .285, .19))
@model('dshkfoot', whole=True)      # the tall stand it is given for firing at aircraft
def dshkfoot():
    lathe([(.055, .62), (.062, .66), (.062, .98), (.085, 1.0), (.085, 1.09), (.050, 1.11), (.050, 1.30), (.075, 1.31), (.075, 1.36), (0, 1.36)], (0, 0, 0), 9, PLAIN, GUNGREEN)
    for i in range(3): a = i * 2.0944 + .52; d = A((math.cos(a), 0, math.sin(a))); s = A((-d[2], 0, d[0])); tube([d * .05 + (0, 1.05, 0), d * 1.02 + (0, .05, 0)], [.036, .028], PLAIN, GUNGREEN * .95, 6); pole(d * .05 + (0, .68, 0), d * .56 + (0, .53, 0), .016, PLAIN, GUNGREEN * .8, sides=4, seg=1, bend=0); box(d * 1.04 + (0, .035, 0), (.10, .018, .055), PLAIN, IRON * 1.2, rot(0, -a), .4); tube([d * 1.02 + (0, .10, 0), d * 1.10 + (0, -.12, 0)], .013, PLAIN, IRON, 4)
@model('dshk', ground=-GH, whole=True)      # the 12.7: finned barrel, clamshell brake, ring sight, two pads for the shoulders. It turns about 0, its muzzle towards +z
def dshk():
    Z = rot(math.pi / 2); L = lambda pts, at=(0, 0, 0), n=8, t=IRON, **k: lathe(pts, at, n, PLAIN, t, M=Z, tile=.4, **k); b = lambda c, h, t=IRON, M=None, **k: box(c, h, PLAIN, t, M, .4, **k)
    b((0, .045, -.05), (.052, .062, .33)); b((0, .118, -.10), (.046, .014, .22), IRON * 1.35); b((0, .045, -.40), (.060, .070, .025), IRON * 1.2); b((0, -.035, .0), (.030, .030, .20), GUNGREEN); [b((s * .068, .0, .0), (.010, .085, .055), GUNGREEN * .9) for s in (-1, 1)]; tube([(-.085, 0, 0), (.085, 0, 0)], .020, PLAIN, IRON * 1.6, 6)
    fins = [(.036, .28)]; 
    for i in range(13): z = .30 + i * .042; fins += [(.030, z), (.047, z + .012), (.047, z + .021)]
    L(fins + [(.030, .86), (.026, .90), (.024, 1.30), (.034, 1.31), (.050, 1.36), (.062, 1.43), (.062, 1.47), (.030, 1.475)], (0, .045, 0)); L([(.0, 1.476), (.030, 1.476)], (0, .045, 0), 8, IRON * .3); L([(.017, .26), (.017, .98), (0, .99)], (0, -.018, 0), 6, IRON * 1.15); b((0, .010, .97), (.018, .045, .028)); b((0, .10, 1.24), (.006, .035, .010), fine=True)
    b((-.20, .02, .03), (.085, .13, .17), GUNGREEN * 1.05); b((-.20, .155, .03), (.090, .008, .175), GUNGREEN * .8); tube([(-.12, .13, .03), (-.07, .15, .03), (-.02, .13, .03)], .030, PLAIN, (.50, .39, .17), 5)      # the belt box
    for s in (-1, 1): tube([(s * .045, .05, -.42), (s * .10, .06, -.47), (s * .10, -.09, -.48)], .016, PLAIN, IRON * 1.4, 5); tube([(s * .06, -.02, -.30), (s * .19, -.06, -.52), (s * .20, -.04, -.80)], .014, PLAIN, GUNGREEN, 5); tube([(s * .20, .09, -.81), (s * .20, .0, -.85), (s * .20, -.13, -.80)], .030, CLOTH, (.40, .34, .24), 5)      # spade grips, and the shoulder pads
    tube([(0, .12, -.22), (.0, .30, -.20)], .010, PLAIN, IRON * 1.3, 4); c = A((0, .40, -.20)); q = np.linspace(0, 2 * math.pi, 15); [tube([c + (math.cos(a) * r, math.sin(a) * r, 0) for a in q], .006, PLAIN, IRON * 1.2, 3, False) for r in (.13, .055)]; [tube([c - A(d) * .13, c + A(d) * .13], .004, PLAIN, IRON * 1.2, 3, False, fine=True) for d in ((1, 0, 0), (0, 1, 0))]
GRIP = [(.10, -.02, -.475), (-.10, -.02, -.475)]      # where hands go, kept in step with js/camp.js

BX = 4.76      # a Mekong sampan, bow towards +x, water a little below 0
def lines(x): u = abs(x) / BX; return .06 + .80 * max(0, 1 - u ** 2.7) ** .8, .43 + .50 * u ** 2.8, -.20 + .82 * u ** 3.2      # half its beam, the height of its side and of its keel
@model('sampan', ground=-.30, whole=True)
def sampan():
    X = np.r_[-BX, np.linspace(-4.45, 4.45, 15), BX]; sec = lambda x, g=0.: (lambda w, s, k: [(0., k + g), (.50 * w - g * .6, k + .035 + g), (.79 * w - g, k + (s - k) * .36 + g * .4), (.93 * w - g, k + (s - k) * .68), (w - g, s)])(*lines(x)); S = A([sec(x) for x in X]); I = A([sec(x, .028) for x in X]); m = len(X)
    wet = lambda y: np.clip((y + .02) / .16, 0, 1)[..., None]; plank = lambda y, k: (A((.34, .33, .25)) * (1 - wet(y)) + A((1.12, 1.03, .88)) * wet(y)) * k; GID[0] += 1; GID[1] = GID[0]      # the hull goes down in one piece
    for s in (-1, 1):
        for j in range(4):      # strakes, each lapped over the one below
            for Q, side, k in ((S, 1, rr(.80, 1.12)), (I, -1, rr(.60, .78))):
                a, b = Q[:, j], Q[:, j + 1]; lap = .018 * side * (j > 0); V = A([(X[i], a[i, 1] - (.012 if j else 0), s * (a[i, 0] + lap)) for i in range(m)] + [(X[i], b[i, 1], s * b[i, 0]) for i in range(m)]); F = gridF(m, 2, (s * side) < 0); fn = np.cross(V[F[0, 1]] - V[F[0, 0]], V[F[0, 2]] - V[F[0, 0]]); o = rr(0, 1); add(V, F if fn @ A((0, -.3, s)) * side > 0 else F[:, ::-1], [(t * .25 + o, X[i] / 1.7 + o) for t in (0, 1) for i in range(m)], WOOD, plank(V[:, 1], k) if side > 0 else A((.95, .87, .74)) * k)
        P = [(x, lines(x)[1] + .012, s * (lines(x)[0] + .004)) for x in X]; tube(P, .036, WOOD, (1.42, 1.28, 1.04), 4)      # the rail, rubbed pale
        x = 3.62; w = lines(x); c = A((x, w[2] + (w[1] - w[2]) * .74, s * (w[0] * .945 + .030))); t = norm(A((1, .20, -s * .42))); up = norm(A((0, 1, s * .28))); nn = norm(np.cross(t, up)) * s * (1 if np.cross(t, up)[2] > 0 else -1)
        for r, g, col in ((.105, 0, (.86, .82, .72)), (.050, .008, (.05, .045, .04))): e = [c + nn * g] + [c + nn * g + t * math.cos(a) * r * 1.25 + up * math.sin(a) * r * .78 for a in np.arange(9) / 9 * 6.2832]; f = A([(0, 1 + i, 1 + (i + 1) % 9) for i in range(9)]); q = np.cross(e[1] - e[0], e[2] - e[0]); add(e, f if q[2] * s > 0 else f[:, ::-1], np.zeros((10, 2)), PLAIN, col, np.repeat([nn], 10, 0))      # eyes, so that it can see where it is going
    for x0, x1, y in [(-3.75 + i * .30, -3.75 + i * .30 + .275, .165) for i in range(25)] + [(s * (3.92 + i * .17), s * (3.92 + i * .17 + .155), lines(3.92 + i * .17)[1] - .05) for i in range(4) for s in (-1, 1)]:      # loose boards to stand on
        x0, x1 = min(x0, x1), max(x0, x1); f = lambda x: float(np.interp(y, [q[1] for q in sec(x, .028)], [q[0] for q in sec(x, .028)])); w0, w1 = f(x0), f(x1); h = y + rr(-.008, .008); add([(x0, h, -w0), (x0, h, w0), (x1, h, w1), (x1, h, -w1)], [(0, 1, 2), (0, 2, 3)], [(0, 0), (0, w0), (.27, w0), (.27, 0)] + A((rr(0, 1), rr(0, 1))), WOOD, A((1.12, 1.02, .86)) * rr(.66, 1.08), np.repeat([(0, 1, 0)], 4, 0))
    for x in (-2.62, 2.72): w = lines(x); box((x, w[1] - .05, 0), (.09, .022, w[0] - .02), WOOD, (1.0, .92, .78))
    pole((-4.30, .55, -.16), (-4.26, 1.12, -.18), .030, WOOD, (.9, .8, .68), sides=5, seg=1); pole((-3.35, 1.42, -.30), (-6.05, .02, -.02), .026, WOOD, (1.1, 1., .85), sides=5, seg=2, taper=1); d = norm(A((-2.7, -1.4, .28))); box(A((-6.05, .02, -.02)) + d * .30, (.36, .010, .085), WOOD, (1.1, 1., .85), rot(0, -.10, .478)); GID[1] = None
@model('sampanload', ground=-.30)      # what comes off when it is hit: the hood, the guns, the rice
def sampanload():
    n = 11
    for i, (x0, x1) in enumerate(((-1.90, -1.02), (-1.14, -.26), (-.38, .50), (.02, .92))):      # a hood of woven mats, each lapped under the next
        g = .02 * (i % 2); a = np.linspace(0, math.pi, n); lx = np.linspace(x0, x1, 3); arc = lambda x, t, o=0.: (lambda w, s: A((x, s - .06 + max(math.sin(t), 0) ** .8 * (.86 + g + o), math.copysign(abs(math.cos(t)) ** .75, math.cos(t)) * (w + .015 + g + o))))(*lines(x)[:2]); V = A([arc(x, t) for x in lx for t in a]); F = gridF(n, 3); fn = np.cross(V[F[8, 1]] - V[F[8, 0]], V[F[8, 2]] - V[F[8, 0]]); F = F if fn[1] > 0 else F[:, ::-1]; uv = [(x / .8, t * .95) for x in lx for t in a]; GID[0] += 1; GID[1] = GID[0]; col = A((1.18, 1.05, .82)) * rr(.86, 1.05); add(V, F, uv, MAT, col); add(V - (0, .015, 0), F[:, ::-1], uv, MAT, col * .55); GID[1] = None
        for x in (x0 + .03, x1 - .03) if i in (0, 3) else (x1 - .03,): tube([arc(x, t, .025) for t in a], .020, BAMBOO, bam(1.05), 4, False)
    for t in (.42, 1.05, 2.09, 2.72): pole(A((-1.95, .43 - .06 + math.sin(t) ** .8 * .91, math.copysign(abs(math.cos(t)) ** .75, math.cos(t)) * .83)), A((.98, .43 - .06 + math.sin(t) ** .8 * .92, math.copysign(abs(math.cos(t)) ** .75, math.cos(t)) * .86)), .015, sides=4, seg=2, fine=t in (.42, 2.72))
    pole((-2.75, 1.34, .16), (2.35, 1.38, .06), .026, seg=3, sides=5)      # the pole it is pushed along with, stowed on top
    B = [(1.62, -.30, .56, .17, .03), (1.66, .10, .56, .17, -.04), (1.58, .42, .56, .13, .02)]; [ammo((x, .18, z), (1.12, .28, hz * 2), a) for x, z, _, hz, a in B]; ammo((1.60, .47, -.10), (1.12, .28, .34), .10); drape([(x, z, hx, hz, a, .50) for x, z, hx, hz, a in B] + [(1.60, -.10, .56, .17, .10, .80)], 1.0, 1.72, -.56, .62, MAT, (1.10, 1.0, .80), 6, 9, .75)
    sackpile((2.48, .15, -.20), (2, 1), .2); jar((-2.55, .17, .34), .42); flatbasket((-2.52, .18, -.30), .26, (.70, .62, .42))

# ---------- the bridge: nine bays of poles and planks. 0 is where the bearers sit ----------
SPAN = 5.1111 / 1.36; PZ = 1.35 / 1.36
def damp(q): T, y = q['T'], q['V'][:, 1]; q['T'] = T * (.42 + .58 * np.clip((y + 1.95) / .35, 0, 1))[:, None] * (1 - .10 * (y < -1.6))[:, None]      # dark where the river has been
@model('bent', ground=-6)      # the legs: two pairs, leaning in, cross-braced and lashed
def bent():
    z = lambda y: PZ - .045 * (y + 2.1)
    for s in (-1, 1):
        for k, (x, top) in enumerate(((-.085, rr(.98, 1.10)), (.095, rr(.10, .20)))): ys = [-4.6, -2.3, -1.6, -.4, top]; tube([(x + rr(-.03, .03), y, s * (z(y) + rr(-.02, .02))) for y in ys], [.092, .088, .084, .078, .068], WOOD if k else BAMBOO, (A((1.0, .92, .80)) * rr(.8, 1.1)) if k else bam(.95), 7); damp(kit.PARTS[-3]); lash((.005, -.10, s * z(-.1)), (0, 1, 0), .175, .12); lash((.005, -1.52, s * z(-1.5)), (0, 1, 0), .175, .10)
    for x in (-.20, .20): pole((x, -.115, -1.22 - rr(0, .15)), (x, -.115, 1.22 + rr(0, .15)), .070, WOOD, A((.95, .88, .76)) * rr(.8, 1.1), sides=6)
    pole((.19, -.30, -1.02), (.20, -1.72, 1.10), .045, sides=5); pole((-.19, -.30, 1.02), (-.20, -1.72, -1.10), .045, sides=5); pole((.0, -1.56, -1.25), (.0, -1.50, 1.28), .048, sides=5)
def span(rail, bare):
    for z in (-.56, .02, .58): pole((-SPAN / 2 - rr(.12, .30), .022, z + rr(-.04, .04)), (SPAN / 2 + rr(.12, .30), .022, z + rr(-.04, .04)), .068, WOOD, A((.92, .85, .74)) * rr(.8, 1.05), sides=6)
    x = -SPAN / 2 + .02; i = 0
    while x < SPAN / 2 - .10:      # whatever came to hand: planks, half planks, a bundle of split bamboo
        i += 1; w = rr(.17, .31); w = min(w, SPAN / 2 - x); q = rr(-.05, .05); ln = rr(.74, .92)
        if i in bare: x += w; continue
        if R.random() < .20: [pole((x + .035 + k * .075, .118, -ln + rr(-.1, .1)), (x + .035 + k * .075 + rr(-.02, .02), .118, ln + rr(-.1, .1)), .036, sides=4, seg=1) for k in range(max(1, int(w / .075)))]
        else: box((x + w / 2, .108 + rr(-.004, .010), rr(-.07, .07)), (w / 2 - .008, .018, ln), WOOD, A((1.04, 1.04, 1.02)) * rr(.66, 1.22), rot(rr(-.012, .012), q * .8, rr(-.03, .03)), .9)
        x += w + rr(.0, .018)
    Z = .90; pole((-SPAN / 2 - .22, rr(.90, .97), -Z), (SPAN / 2 + .22, rr(.88, .95), -Z), .034, seg=4, sides=5, bend=.018); pole((-SPAN / 2 - .1, .48, -Z - .02), (SPAN / 2 + .1, .52, -Z - .02), .022, seg=2, sides=4, fine=True); pole((.1, -.05, -Z), (.06, 1.02, -Z - .03), .032, sides=5)
    if rail == 0: pole((-SPAN / 2 - .22, .92, Z), (SPAN / 2 + .22, .86, Z), .030, seg=4, sides=5, bend=.03); pole((-.3, -.05, Z), (-.26, .98, Z + .03), .030, sides=5)
    elif rail == 1: pole((-SPAN / 2 - .20, .90, Z), (SPAN / 2 - .5, .16, Z - .10), .030, seg=2, sides=5)      # this one has come down at one end
    else: tube([(-SPAN / 2 + t * SPAN, .92 - .26 * math.sin(math.pi * t), Z) for t in np.linspace(0, 1, 6)], .014, CLOTH, (.95, .82, .58), 4, False)      # only a rope
@model('span', ground=-6)
def span1(): span(0, ())
@model('span2', ground=-6)
def span2(): span(1, (9,))
@model('span3', ground=-6)
def span3(): span(2, ())


# ---------- the town: narrow shophouses under tile and tin, a church, a market hall. Colonial plaster gone soft in the rain ----------
T_STONE, T_TEAK, T_IRON = (.82, .79, .72), (.70, .60, .50), (.50, .48, .46)
@one
def sheet(EL, ER, RR_, RL, layer, th=.09, tint=(1, 1, 1), tile=1.7, step=1.5):      # a flat piece of roof with some thickness to it. Corners seen from outside: eave left, eave right, ridge right, ridge left
    P = [A(v, float) for v in (EL, ER, RR_, RL)]; n = norm(np.cross(P[1] - P[0], P[3] - P[0])); n = n if n[1] > 0 else -n; W, L = np.linalg.norm(P[1] - P[0]), np.linalg.norm(P[3] - P[0]); a, b = max(2, int(W / step) + 1), max(2, int(L / step) + 1); at = lambda s, t: (P[3] + (P[2] - P[3]) * s) * (1 - t) + (P[0] + (P[1] - P[0]) * s) * t; S, T = np.linspace(0, 1, a), np.linspace(0, 1, b); o = rr(0, 1); F = gridF(a, b)
    for h, sg in ((th, 1), (0, -1)):
        V = A([at(s, t) + n * h + (n * .02 * float(noise3(at(s, t), 1.3)) if h else 0) for t in T for s in S]); f = np.cross(V[F[0, 1]] - V[F[0, 0]], V[F[0, 2]] - V[F[0, 0]]); add(V, F if f @ n * sg > 0 else F[:, ::-1], [(s * W / tile + o, t * L / tile) for t in T for s in S], layer if sg > 0 else WOOD, A(tint) if sg > 0 else (.5, .45, .4))
    for i in range(4): p, q = P[i], P[(i + 1) % 4]; e = norm(np.cross(n, q - p)); e = e if e @ (p - sum(P) / 4) > 0 else -e; V = A([p, q, q + n * th, p + n * th]); f = np.cross(V[1] - V[0], V[2] - V[0]); add(V, [(0, 1, 2), (0, 2, 3)] if f @ e > 0 else [(0, 2, 1), (0, 3, 2)], [(0, 0), (1, 0), (1, .1), (0, .1)], layer, A(tint) * .6)
def opening(x, y, z, w, h, col, wide=.5, ang=.0, ax=0):      # a pair of louvred shutters folded back on either side of a window, and the dark of the room behind it
    M = rot(0, ax)
    for s in (-1, 1):
        q = A((x, y, z)); box(q + M @ A((s * (w / 2 + wide / 2 + .02), h / 2, .05)), (wide / 2, h / 2, .025), WOOD, col, M @ rot(0, s * ang), .8)
        for j in range(4): box(q + M @ A((s * (w / 2 + wide / 2 + .02), h * (j + .5) / 4, .085)), (wide * .38, .035, .012), WOOD, A(col) * .72, M @ rot(0, s * ang), .8, fine=True)
def rail(x0, x1, y, z, tint=T_STONE, n=None, h=.62):      # a balcony wall of little cement posts
    box(((x0 + x1) / 2, y + h, z), (abs(x1 - x0) / 2, .05, .08), STUCCO, tint, tile=2); n = n or int(abs(x1 - x0) / .34)
    for i in range(n + 1): x = x0 + (x1 - x0) * i / n; box((x, y + h / 2, z), (.045, h / 2, .045), STUCCO, A(tint) * .92, tile=2)
# painted capitals, as strokes in a box one wide and one high. o and c are drawn as eight-sided rings. After the letter come its marks: ` ' ^ ? over it, . under it, + the horn on the shoulder of O and U
ROUND = [(.30, 0), (.70, 0), (1, .27), (1, .73), (.70, 1), (.30, 1), (0, .73), (0, .27)]
STROKES = dict(A=[[(0, 0), (.5, 1), (1, 0)], [(.2, .36), (.8, .36)]], C=[[ROUND[i] for i in (2, 1, 0, 7, 6, 5, 4, 3)]], E=[[(1, 0), (0, 0), (0, 1), (1, 1)], [(0, .52), (.8, .52)]], G=[[(1, .73), (.70, 1), (.30, 1), (0, .73), (0, .27), (.30, 0), (.70, 0), (1, .2), (1, .48), (.55, .48)]], H=[[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(0, .5), (1, .5)]],
    M=[[(0, 0), (0, 1), (.5, .35), (1, 1), (1, 0)]], N=[[(0, 0), (0, 1), (1, 0), (1, 1)]], O=[ROUND + ROUND[:1]], P=[[(0, 0), (0, 1), (.72, 1), (1, .87), (1, .60), (.72, .46), (0, .46)]], S=[[(1, .80), (.72, 1), (.28, 1), (0, .80), (.12, .58), (.88, .44), (1, .22), (.72, 0), (.28, 0), (0, .20)]], T=[[(0, 1), (1, 1)], [(.5, 1), (.5, 0)]],
    U=[[(0, 1), (0, .27), (.30, 0), (.70, 0), (1, .27), (1, 1)]], X=[[(0, 0), (1, 1)], [(0, 1), (1, 0)]], Y=[[(0, 1), (.5, .5), (1, 1)], [(.5, .5), (.5, 0)]])
OVER = {'`': [[(.30, 1.42), (.62, 1.18)]], "'": [[(.38, 1.18), (.70, 1.42)]], '^': [[(.15, 1.14), (.5, 1.36), (.85, 1.14)]], '?': [[(.36, 1.42), (.62, 1.44), (.64, 1.30), (.48, 1.15)]], '.': [[(.42, -.24), (.58, -.24)]], '+': [[(.86, .94), (1.16, 1.0), (1.20, 1.20)]]}
@one
def board(x, y, z, w, h, col, mark, words):      # a painted sign with a trade on it, in one piece with its board
    box((x, y, z), (w / 2, h / 2, .035), WOOD, col, tile=1.4); L = []
    for c in words:
        if c in OVER: L[-1][1].append(c)
        else: L.append((c, []))
    cap = h * .50; step = min(cap * 1.12, w * .90 / len(L)); lw = step * .66; x0 = x - step * len(L) / 2 + (step - lw) / 2; yb = y - cap * .56; t = cap * .075; V, F = [], []
    for i, (c, marks) in enumerate(L):
        for line in STROKES.get(c, []) + [l for m in marks for l in OVER[m]]:
            for a, b in zip(line, line[1:]):
                p, q = (A((x0 + i * step + u * lw, yb + v * cap)) for u, v in (a, b)); d = (q - p) / np.linalg.norm(q - p); p, q, n = p - d * t * .7, q + d * t * .7, A((-d[1], d[0])) * t; k = len(V); V += [(*(p - n), z + .046), (*(q - n), z + .046), (*(q + n), z + .046), (*(p + n), z + .046)]; F += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
    add(V, F, [(v[0], v[1]) for v in V], PLAIN, mark, [(0, 0, 1)] * len(V), fine=True)
def shell(W, D, H, col, front, back=(), top=None, z0=None):      # four plaster walls. front and back: openings, from the right hand end as you look at them from outside
    z = D / 2; x = W / 2; k = dict(layer=STUCCO, thick=.18, step=1.25, tile=2.6); c = A(col); box((0, .06, 0), (x + .22, .16, z + .3), STUCCO, A(T_STONE) * .8, tile=2.6, stay=True)
    wall((x, z), (-x, z), .1, H, holes=front, tint=c, **k); wall((-x, -z), (x, -z), .1, H, holes=back, tint=c * .95, **k); wall((-x, z), (-x, -z), .1, H, tint=c * .93, top=top, **k); wall((x, -z), (x, z), .1, H, tint=c * .93, top=top, **k)
    box((0, H * .5, -z * .3), (x - .15, .04, z * .6), WOOD, (.30, .27, .24)) if H > 4 else None      # the floor between, so nobody sees the sky through a window
def awning(W, y, z, out, layer, tint, posts=True):
    sheet((-W / 2, y - out * .28, z + out), (W / 2, y - out * .28, z + out), (W / 2, y, z), (-W / 2, y, z), layer, .04, tint, 1.5)
    if posts: [pole((s * (W / 2 - .12), 0, z + out - .1), (s * (W / 2 - .12), y - out * .27, z + out - .1), .05, WOOD, T_TEAK, seg=1, sides=5) for s in (-1, 1)]
def wares(W, z):      # what spills out over the step
    for x in np.linspace(-W * .36, W * .36, 4):
        q = rr(0, 1); (flatbasket((x, .16, z), .40, [(.72, .22, .10), (.42, .62, .18), (.86, .66, .20), (.80, .76, .62)][int(rr(0, 3.99))]) if q < .5 else jar((x, .1, z), rr(.4, .7)) if q < .75 else box((x, .32, z), (.30, .20, .24), WOOD, (1.2, 1.05, .85), rot(0, rr(-.3, .3)), .8))
def shop_two(col, trim, sh, sign, mark, roof, words, D=8.6):      # two floors, a balcony over the street
    W, H = 4.5, 5.9; z = D / 2; f2 = 3.15; g = (lambda s: H + 1.45 * (1 - abs(s / D * 2 - 1))) if roof != 'flat' else None
    shell(W, D, H, col, [(.45, 4.05, .1, 2.45), (.75, 1.65, f2 + .1, f2 + 2.05), (2.85, 3.75, f2 + .1, f2 + 2.05)], [(1.8, 2.7, .1, 2.1), (.8, 1.6, f2 + .7, f2 + 1.8), (2.9, 3.7, f2 + .7, f2 + 1.8)], g)
    for x in (-1.05, 1.05): opening(x, f2 + .1, z + .09, .90, 1.95, sh, .44, rr(.0, .35))
    for s in (-1, 1):      # the side walls: shutters pulled to, a sill under each, and a band where the floor is
        box((s * (W / 2 + .10), f2, -.1), (.035, .07, z - .15), STUCCO, trim, tile=2.6)
        for q, y, h in ((-1.9, f2 + .75, 1.25), (1.5, f2 + .75, 1.25), (-1.9, 1.05, 1.1)):
            box((s * (W / 2 + .13), y - .06, q), (.07, .045, .62), STUCCO, trim, tile=2.6)
            for e in (-1, 1): box((s * (W / 2 + .11), y + h / 2, q + e * .25), (.03, h / 2, .235), WOOD, A(sh) * rr(.8, 1.0), tile=.8)
    for i in range(7): x = -2.0 + i * .22 if i < 4 else 2.0 - (i - 4) * .22; box((x, 1.25, z - .10 + .07 * (i % 2)), (.105, 1.17, .02), WOOD, A(sh) * rr(.8, 1.0), rot(0, .5 * (-1) ** i), .8)      # the folding doors, pushed back
    box((0, f2 - .02, z + .48), (W / 2, .08, .55), STUCCO, trim, tile=2.6); rail(-W / 2 + .06, W / 2 - .06, f2 + .05, z + .98, trim)
    for s in (-1, 1): box((s * (W / 2 - .05), f2 + .38, z + .5), (.05, .32, .48), STUCCO, trim, tile=2.6); box((s * (W / 2 - .06), H / 2, z + .05), (.13, H / 2, .10), STUCCO, trim, tile=2.6)
    box((0, H + .02, z + .10), (W / 2 + .1, .11, .20), STUCCO, trim, tile=2.6); box((0, H + .42, z + .02), (W / 2, .40, .09), STUCCO, col, tile=2.6); box((0, H + .98, z + .02), (W * .24, .28, .08), STUCCO, col, tile=2.6); box((0, H + 1.28, z + .03), (W * .27, .05, .12), STUCCO, trim, tile=2.6)
    board(0, 2.72, z + .13, 3.5, .56, sign, mark, words); awning(W - .2, 2.42, z + .1, 1.35, CLOTH if roof != 'tin' else TIN, A(sign) * 1.1 if roof != 'tin' else (1, 1, 1)); wares(W, z + .95)
    if roof == 'flat':
        box((0, H + .02, 0), (W / 2, .09, z), STUCCO, A(T_STONE) * .82, tile=2.6); [box((s * W / 2 * .97, H + .36, 0), (.07, .34, z), STUCCO, A(col) * .9, tile=2.6) for s in (-1, 1)]; box((0, H + .36, -z * .98), (W / 2, .34, .07), STUCCO, A(col) * .9, tile=2.6); box((-W * .22, H + 1.05, -z * .62), (.95, 1.0, 1.1), STUCCO, A(col) * .85, tile=2.6); sheet((-W * .22 - 1.1, H + 2.0, -z * .62 + 1.3), (-W * .22 + 1.1, H + 2.0, -z * .62 + 1.3), (-W * .22 + 1.1, H + 2.3, -z * .62 - 1.3), (-W * .22 - 1.1, H + 2.3, -z * .62 - 1.3), TIN, .04); lathe([(.50, 0), (.52, .9), (.46, 1.0), (0, 1.02)], (1.35, H + .1, -z * .75), 10, TIN, (.9, .9, .9)); jar((1.5, H + .1, -.4), .6)
    else: roof2(W, D, H, 1.45, TILE if roof == 'tile' else TIN)
def roof2(W, D, H, up, layer, o=.35, e=.45, tint=(1, 1, 1)):      # a plain gable, its ridge along the street
    z, x = D / 2 + e, W / 2 + (o if o else 0); s = up / (D / 2); y0 = H - s * e + .05; y1 = H + up + .05; sheet((-x, y0, z - (.35 if o < .2 else 0)), (x, y0, z - (.35 if o < .2 else 0)), (x, y1, 0), (-x, y1, 0), layer, .10, tint); sheet((x, y0, -z), (-x, y0, -z), (-x, y1, 0), (x, y1, 0), layer, .10, tint); tube([(-x, y1 + .1, 0), (0, y1 + .08, 0), (x, y1 + .1, 0)], .13, TILE if layer == TILE else TIN, A(tint) * .9, 6, True, 1.2)
def shop_one(col, sh, sign, mark, layer, words, D=7.6):      # one floor, a deep porch
    W, H = 4.8, 3.15; z = D / 2; shell(W, D, H, col, [(.5, 4.3, .1, 2.35)], [(1.9, 2.8, .1, 2.05)], lambda s: H + 1.35 * (1 - abs(s / D * 2 - 1))); roof2(W, D, H, 1.35, layer, .22)
    for i in range(6): x = -2.0 + i * .26 if i < 3 else 2.0 - (i - 3) * .26; box((x, 1.2, z - .05 + .07 * (i % 2)), (.12, 1.12, .02), WOOD, A(sh) * rr(.8, 1.05), rot(0, .5 * (-1) ** i), .8)
    awning(W, 2.72, z + .3, 1.9, TIN if layer == TILE else CLOTH, (1, 1, 1) if layer == TILE else A(sign) * 1.15); board(rr(-.3, .3), 2.98, z + .62, 3.0, .52, sign, mark, words); wares(W, z + 1.0); sackpile((1.7, .1, z + .5), (2, 1), 1.5)
T_OCHRE, T_BLUE, T_GREEN, T_PINK, T_WHITE, T_CREAM = (1.12, .84, .44), (.62, .80, .90), (.66, .84, .66), (1.08, .74, .64), (1.05, 1.03, .97), (1.10, .98, .74)
T_TEAL, T_RED, T_SKY, T_MOSS, T_YEL = (.26, .52, .50), (.72, .17, .12), (.28, .46, .66), (.30, .44, .26), (1.15, .86, .26); T_IVORY = (1.4, 1.3, 1.05)
@model('shop')
def shop(): shop_two(T_OCHRE, T_STONE, T_TEAL, T_RED, T_YEL, 'tile', "PHO+?")
@model('shop2')
def shop2(): shop_two(T_BLUE, T_WHITE, T_SKY, T_SKY, T_IVORY, 'flat', "TA.P HO'A", 9.0)
@model('shop3')
def shop3(): shop_two(T_CREAM, T_STONE, T_MOSS, T_MOSS, T_IVORY, 'tin', 'CA` PHE^', 8.2)
@model('shop4')
def shop4(): shop_two(T_PINK, T_WHITE, T_TEAL, T_YEL, T_RED, 'flat', "NHA` THUO^'C", 8.4)
@model('shop5')
def shop5(): shop_one(T_GREEN, T_TEAK, T_RED, T_YEL, TILE, "MAY A'O")
@model('shop6')
def shop6(): shop_one(T_WHITE, T_SKY, T_SKY, T_IVORY, TIN, 'SU+?A XE')
@model('shop7')
def shop7(): shop_one(T_OCHRE, T_MOSS, T_YEL, T_RED, TILE, 'GA.O', 8.4)

@model('church')      # the parish church, the tallest thing in the valley that anybody built
def church():
    W, D, H = 7.0, 13.0, 5.4; z = D / 2; x = W / 2; col = T_CREAM; k = dict(layer=STUCCO, thick=.24, step=1.4, tile=2.6); up = 2.9; win = [(1.3 + i * 2.3, 2.1 + i * 2.3, 1.5, 3.9) for i in range(5)]; box((0, .1, 0), (x + .5, .2, z + 1.2), STUCCO, A(T_STONE) * .85, tile=2.6, stay=True)
    wall((-x, z), (-x, -z), .1, H, holes=win, tint=A(col) * .95, **k); wall((x, -z), (x, z), .1, H, holes=win, tint=A(col) * .95, **k); g = lambda s: H + up * (1 - abs(s / W * 2 - 1)); wall((-x, -z), (x, -z), .1, H, top=g, tint=A(col) * .95, **k); wall((x, z), (-x, z), .1, H, holes=[(2.6, 4.4, .1, 2.9)], top=g, tint=col, **k)
    for s in (-1, 1):
        sheet((s * (x + .5), H - .42, -s * (z + .3)), (s * (x + .5), H - .42, s * (z + .3)), (0, H + up + .1, s * (z + .3)), (0, H + up + .1, -s * (z + .3)), TILE, .12)
        for i in range(6): q = -z + .15 + i * 2.3 + .6; box((s * (x + .28), 1.9, q), (.26, 1.9, .20), STUCCO, T_STONE, tile=2.6); box((s * (x + .16), 4.2, q), (.14, .7, .18), STUCCO, T_STONE, tile=2.6)
        for i in range(5): box((s * (x - .02), 2.7, -z + 1.7 + i * 2.3 - .0), (.03, 1.2, .42), WOOD, (.34, .42, .44))
    tube([(0, H + up + .2, -z - .3), (0, H + up + .2, z + .3)], .15, TILE, (.9, .9, .9), 6, True, 1.2)
    # the bell tower stands out in front, the door under it
    t, zt, h = 1.55, z + .9, 10.4; c = A(col)
    for a, b, hs in (((t, zt + t), (-t, zt + t), [(.8, 2.3, .1, 2.8), (1.05, 2.05, 7.6, 9.6)]), ((-t, zt - t), (t, zt - t), [(1.05, 2.05, 7.6, 9.6)]), ((-t, zt + t), (-t, zt - t), [(1.05, 2.05, 7.6, 9.6)]), ((t, zt - t), (t, zt + t), [(1.05, 2.05, 7.6, 9.6)])): wall(a, b, .1, h, holes=hs, tint=c, **k)
    for y, e in ((3.4, .16), (7.0, .16), (h, .26)): box((0, y, zt), (t + e, .11, t + e), STUCCO, T_STONE, tile=2.6)
    for sx in (-1, 1):
        for sz in (-1, 1): box((sx * t, h / 2, zt + sz * t), (.17, h / 2, .17), STUCCO, T_STONE, tile=2.6); box((sx * (t + .02), h + .55, zt + sz * (t + .02)), (.16, .5, .16), STUCCO, T_STONE, tile=2.6)
    lathe([(.42, 7.9), (.36, 8.1), (.26, 8.5), (.20, 8.75), (0, 8.8)], (0, 0, zt), 10, PLAIN, (.46, .40, .22)); q = t + .12
    for a in range(4): M = rot(0, a * math.pi / 2); P = [M @ A(v) + A((0, 0, zt)) for v in ((-q, h + .1, q), (q, h + .1, q), (.10, h + 3.5, .10), (-.10, h + 3.5, .10))]; sheet(*P, TILE, .06, step=1.8)
    box((0, h + 4.25, zt), (.06, .85, .06), WOOD, (1.5, 1.45, 1.35)); box((0, h + 4.55, zt), (.42, .06, .06), WOOD, (1.5, 1.45, 1.35)); box((0, 1.4, zt + t - .12), (.72, 1.35, .04), WOOD, (.62, .40, .28))
    for i in range(3): box((0, .06 + i * .0, zt + t + .5 + i * .35), (1.5 + i * .3, .15 - i * .045, .30), STUCCO, T_STONE, tile=2.6, stay=True)

@model('market')      # posts and a tin roof, open all round
def market():
    W, D, H = 9.0, 5.6, 2.7; box((0, .05, 0), (W / 2 + .3, .13, D / 2 + .3), STUCCO, A(T_STONE) * .8, tile=2.6, stay=True)
    for x in np.linspace(-W / 2, W / 2, 4):
        for z in (-D / 2, D / 2): box((x, H / 2, z), (.10, H / 2, .10), WOOD, T_TEAK)
        pole((x, H, -D / 2), (x, H, D / 2), .06, WOOD, T_TEAK, seg=1)
    roof2(W, D, H, 1.3, TIN, .5, .8)
    for i in range(4): x = -W / 2 + 1.4 + i * 2.05; z = (-1) ** i * 1.0; box((x, .82, z), (.80, .04, .55), WOOD, (1.1, 1, .85)); [box((x + a * .7, .42, z + b * .45), (.04, .40, .04), WOOD, T_TEAK) for a in (-1, 1) for b in (-1, 1)]; [flatbasket((x + a * .38, .87, z), .34, f) for a, f in ((-1, (.42, .62, .18)), (1, [(.72, .22, .10), (.86, .66, .20)][i % 2]))]

@model('mast')      # a power pole with its crossarm, a lamp on a bracket
def mast(): pole((0, -.4, 0), (.05, 6.6, 0), .11, WOOD, (.80, .74, .68), .004, 7); box((.05, 6.0, 0), (.85, .05, .05), WOOD, (.75, .70, .62)); [lathe([(.05, 0), (.06, .06), (.03, .14), (0, .15)], (.05 + x, 6.05, 0), 6, PLAIN, (1.2, 1.15, 1.05)) for x in (-.75, -.35, .35, .75)]; pole((.05, 5.2, 0), (.05, 5.35, .9), .03, WOOD, T_IRON, seg=1, sides=4); lathe([(.22, 0), (.05, .14), (0, .15)], (.05, 5.22, .95), 8, TIN, (.9, .9, .9))
@model('cityfence')      # a low garden wall of plastered brick
def cityfence(): box((0, .55, 0), (1.22, .55, .08), STUCCO, T_CREAM, tile=2.6); box((0, 1.12, 0), (1.24, .05, .13), STUCCO, T_STONE, tile=2.6); box((-1.15, .68, 0), (.14, .68, .14), STUCCO, T_STONE, tile=2.6)

# ---------- the square ----------
@model('stall')      # a market stall under a faded awning, and what was left on it
def stall():
    c = [T_RED, T_SKY, T_YEL][1]; [pole((x, -.1, z), (x, 2.35 if z < 0 else 2.0, z), .035, BAMBOO, seg=1, sides=5) for x in (-1.25, 1.25) for z in (-.8, .8)]
    for i in range(4): x0, x1 = -1.45 + i * .725, -1.45 + (i + 1) * .725; sheet((x0, 1.92, 1.1), (x1, 1.92, 1.1), (x1, 2.42, -1.0), (x0, 2.42, -1.0), CLOTH, .03, c if i % 2 else (1.05, 1.0, .88))
    box((0, .80, 0), (1.15, .035, .60), WOOD, (1.1, 1.0, .85)); [box((x, .39, z), (.04, .40, .04), WOOD, T_TEAK) for x in (-1.05, 1.05) for z in (-.5, .5)]
    for x, f in ((-.75, (.42, .62, .18)), (0, (.80, .30, .10)), (.75, (.86, .66, .20))): flatbasket((x, .85, .08), .33, f)
    flatbasket((-1.6, .05, .5), .38, (.80, .76, .62)); jar((1.65, 0, .3), .6); box((1.5, .2, -.5), (.30, .20, .24), WOOD, (1.2, 1.05, .85), rot(0, .3), .8)
@one
def wheel(p, r=.31, w=.08): lathe([(0, -w), (r * .8, -w), (r, -w * .6), (r, w * .6), (r * .8, w), (0, w)], p, 14, PLAIN, (.10, .10, .10), M=rot(math.pi / 2)); lathe([(0, -w - .012), (r * .5, -w - .012), (r * .5, w + .012), (0, w + .012)], p, 10, PLAIN, (.75, .74, .70), M=rot(math.pi / 2))
@model('lambro')      # the three-wheeled bus of every market town: a scooter's nose and a bench box behind. Nose along +x
def lambro():
    c, w = A((.30, .58, .62)), A((1.1, 1.06, .95)); [wheel((-.95, .31, s * .66)) for s in (-1, 1)]; wheel((1.35, .31, 0)); box((-.55, .50, 0), (1.05, .06, .66), PLAIN, c * .6)
    for s in (-1, 1): box((-.55, .72, s * .65), (1.05, .31, .03), PLAIN, c); box((-.55, 1.02, s * .66), (1.07, .035, .035), PLAIN, w); [box((x, 1.36, s * .63), (.02, .34, .02), PLAIN, c * .7) for x in (-1.55, -.55, .42)]; box((-.55, .72, s * .42), (1.0, .04, .18), WOOD, (.9, .55, .4))
    box((.48, .95, 0), (.03, .44, .66), PLAIN, c); box((-.40, 1.72, 0), (1.32, .035, .72), CLOTH, (1.0, .92, .72)); box((-.40, 1.66, 0), (1.34, .03, .74), PLAIN, w)
    box((1.02, .52, 0), (.52, .05, .56), PLAIN, c * .6); sheet((1.62, .50, -.52), (1.62, .50, .52), (1.42, 1.18, .50), (1.42, 1.18, -.50), PLAIN, .04, c); box((1.60, .72, 0), (.10, .28, .20), PLAIN, w); lathe([(0, -.04), (.09, -.03), (.09, .03), (0, .05)], (1.64, .98, 0), 10, PLAIN, (1.3, 1.3, 1.2), M=rot(0, 0, -math.pi / 2)); [pole((1.42, 1.16, s * .48), (.86, 1.68, s * .54), .02, PLAIN, c * .7, seg=1, sides=4) for s in (-1, 1)]; pole((1.36, 1.10, -.28), (1.36, 1.10, .28), .018, PLAIN, (.2, .2, .2), seg=1, sides=4); box((.80, .80, 0), (.22, .22, .42), PLAIN, (.16, .14, .13))
    for x, z in ((-1.1, -.2), (-.5, .15), (-.0, -.15)): box((x, 1.90, z), (.24, .15, .20), WOOD, (1.2, 1.05, .85), rot(0, rr(-.4, .4)), .8)
@model('shrine')      # Our Lady on a stepped plinth in front of the church, whitewashed every spring until this one
def shrine():
    for i, (w, h) in enumerate(((1.25, .16), (.95, .34), (.62, .60))): box((0, h * .5 + (.0, .1, .3)[i], 0), (w, h * .5 + .05, w), STUCCO, T_STONE if i < 2 else T_WHITE, tile=2.6, stay=i == 0)
    box((0, 1.35, 0), (.42, .46, .42), STUCCO, T_WHITE, tile=2.6); box((0, 1.84, 0), (.52, .05, .52), STUCCO, T_STONE, tile=2.6); figure((0, 1.88, 0))
    for s in (-1, 1): jar((s * .95, .42, .7), .4)
@one
def figure(p):
    p = A(p, float); w = (1.25, 1.24, 1.20); lathe([(0, 0), (.30, 0), (.31, .06), (.25, .35), (.21, .75), (.23, 1.05), (.20, 1.22), (.09, 1.33), (.0, 1.35)], p, 14, PLAIN, w, (1, .82)); lathe([(0, 1.28), (.10, 1.31), (.135, 1.43), (.12, 1.54), (.05, 1.61), (0, 1.62)], p, 10, PLAIN, (.62, .80, 1.0)); lathe([(0, 1.34), (.07, 1.36), (.085, 1.45), (.06, 1.53), (0, 1.55)], p + (0, 0, .055), 8, PLAIN, w)
    for s in (-1, 1): tube([p + (s * .19, 1.18, .02), p + (s * .22, .98, .12), p + (s * .03, 1.02, .24)], [.07, .065, .035], PLAIN, w, 6)

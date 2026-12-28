# The inside of the Huey: cabin, cockpit and everything lying about in it. Run bake.py, which calls this.
from kit import *
pi = math.pi
PNT, PND, QLT, FLR, BLK, OD, ODD, STL, ALU, SEAT = (.168, .196, .148), (.105, .125, .092), (.150, .176, .128), (.150, .156, .142), (.024, .025, .024), (.092, .098, .046), (.060, .066, .032), (.30, .30, .29), (.42, .42, .41), (.110, .124, .092)
KHK, RED, YEL, BRS, WHT = (.215, .185, .100), (.36, .030, .022), (.46, .29, .03), (.50, .32, .10), (.62, .60, .54)
C = .35; FL, CL = -1.21, .756; AFT, FWD = -1.37, 1.325; NEAR, FAR = -.78, 1.48     # middle of the ship; floor and roof; ends; inner faces of the two door walls
back = lambda a=0: (0, pi / 2, a)      # turns a piece made to face +z so that it faces +x
out_ = lambda a=0: (0, pi, a)          # ... so that it faces -z

# ---------- door frames: one pressed section carried round the opening, a rubber seal on its lip ----------
def door(side):
    with at((0, 0, C if side > 0 else C), (0, 0, 0), (1, 1, side)):
        z0, z1 = -.945 - C, NEAR - C; x0, x1, y0, y1, r = -1.225, 1.165, FL + .015, .655, .13; P = []
        for cx, cy, a0, q in ((x1 - r, y1 - r, 0, r), (x0 + r, y1 - r, pi / 2, r), (x0 + .05, y0 + .05, pi, .05), (x1 - .05, y0 + .05, 1.5 * pi, .05)):
            for a in np.linspace(a0, a0 + pi / 2, 9 if q > .1 else 5): P.append((cx + q * math.cos(a), cy + q * math.sin(a), 0))
        U = [(0, 0, 1)] * len(P)
        # across: + is away from the opening. The web faces into the opening; the inner flange lies along the wall
        web = [(-.004, z0), (-.008, z0 + .010), (-.008, z1 - .012), (-.002, z1), (.105, z1), (.110, z1 - .006), (.110, z1 - .018), (.012, z1 - .022), (.012, z0 + .012), (.090, z0 + .012), (.090, z0)]
        sweep(web, P, PAINT, PNT, closed=True, up=U); seal = [(-.020 + .011 * math.cos(a), z0 + .050 + .015 * math.sin(a)) for a in np.arange(8) / 8 * 2 * pi]; sweep(seal, P, CRACKLE, BLK, closed=True, up=U, crease=70)
        sweep([(-.013, z0 + .075), (-.013, z0 + .098), (-.007, z0 + .098), (-.007, z0 + .075)], P, METAL, ALU, closed=True, up=U)
        for x, s in ((x0, -1), (x1, 1)):      # posts: box section with dished holes, a doubler plate and rows of rivets
            box(.150, 1.99, .030, (x + s * .118, (FL + CL) / 2, z1 - .022), PAINT, PNT, r=.004)
            for y in np.arange(-1.02, .60, .235):
                lathe([(.036, -.001), (.036, .003), (.031, .006), (.024, .003), (.021, -.010), (.0001, -.012)], 20, (x + s * .115, y, z1 - .007), PAINT, PND, rot=(pi / 2, 0, 0), solid=False)
            for y in np.arange(-1.17, .73, .0585):
                for q in (.030, .083, .160 + .02): rivet((x + s * q, y, z1 - (.0 if q < .1 else .007)), (0, 0, 1), .0042, tint=PNT)
        for x in np.arange(-1.06, 1.03, .072): rivet((x, y1 + .040, z1), (0, 0, 1), .0042, tint=PNT); rivet((x, y1 + .085, z1), (0, 0, 1), .0042, tint=PNT)
        # sill: a worn tread plate with pressed grip strips, screwed down
        box(2.30, .010, .150, (-.03, y0 + .008, z1 - .085), METAL, (.24, .245, .235), r=.004)
        for q in (-.035, 0, .035): box(2.18, .004, .010, (-.03, y0 + .014, z1 - .080 + q), METAL, (.34, .34, .33), r=.0015)
        for x in np.arange(-1.12, 1.10, .17): bolt((x, y0 + .013, z1 - .020), (0, 1, 0), .0055)
        box(2.62, .055, .030, (-.03, FL + .005, z0 + .008), PAINT, PND, r=.010, seg=2)
        # rail the door slid back on
        box(2.70, .012, .050, (-.03, CL - .022, z0 + .020), METAL, (.20, .20, .19), r=.003)
door(1); door(-1)
# head beam over each door, and the grab rail under it with its clamps
for s in (1, -1):
    with at((0, 0, C), (0, 0, 0), (1, 1, s)):
        z = NEAR - C; box(2.70, .060, .060, (-.03, CL - .034, z + .020), PAINT, PNT, r=.010, seg=2)
        tube([(-1.20, .690, z + .085), (1.13, .690, z + .085)], .0125, METAL, ALU, n=12, sub=1)
        for x in (-1.17, -.60, -.03, .54, 1.10): box(.030, .050, .045, (x, .705, z + .078), PAINT, PND, r=.006); bolt((x, .688, z + .103), (0, 0, 1), .005)

# ---------- floor: four deck panels, screwed seams, sunken tie-down rings, seat studs ----------
for x0, x1 in ((AFT - .04, 1.42), *[(1.42 + .23 * i, 1.65 + .23 * i) for i in range(6)]): grid(lambda u, v: (x0 + u * (x1 - x0), FL, FAR + .06 - v * (FAR - NEAR + .12)), max(2, round((x1 - x0) / .115)), 20, FLOOR, FLR, uvf=lambda u, v: (x0 + u * (x1 - x0), v * 2.38))
for z in (-.21, .35, .91): box(FWD - AFT, .0030, .036, (-.02, FL + .0012, z), FLOOR, tuple(c * .9 for c in FLR), r=.001); [bolt((x, FL + .0022, z + q), (0, 1, 0), .0042) for x in np.arange(-1.30, 1.30, .13) for q in (-.010, .010)]
for x in (-.45, .45): box(.036, .0030, FAR - NEAR, (x, FL + .0016, C), FLOOR, tuple(c * .9 for c in FLR), r=.001)
def ring(x, z, a):
    with at((x, FL + .001, z), (0, a, 0)):
        lathe([(.050, .0005), (.050, .004), (.044, .0055), (.040, .003), (.034, .0008), (.0001, .0006)], 24, (0, 0, 0), METAL, (.20, .20, .19), solid=False); lathe([(.034, .0012), (.0001, .0012)], 24, (0, 0, 0), CRACKLE, BLK, solid=False)
        tube([(.024 * math.cos(t), .006, .024 * math.sin(t)) for t in np.linspace(0, 2 * pi, 15)], .0042, METAL, STL, n=7, sub=1); box(.016, .006, .062, (0, .006, 0), METAL, STL, r=.002)
for x in (-.85, -.10, .85): [ring(x, z, a) for z, a in ((-.52, .3), (.12, 1.2), (.60, 2), (1.18, .8))]
for x in np.arange(-.40, 1.25, .33): [lathe([(.012, 0), (.012, .003), (.006, .004), (.006, .010), (.010, .011), (.009, .014)], 10, (x, FL + .001, z), METAL, STL) for z in (-.36, 1.05)]
decal('load', .30, (.52, FL + .0035, -.02), (-pi / 2, 0, 0))

# ---------- roof: blankets between the frames, lamps, wiring, the crew's intercom ----------
for x0, x1 in ((AFT, -.62), (-.56, .30), (.36, 1.18)):
    for z0, z1 in ((NEAR + .03, .33), (.37, FAR - .03)): quilt(x1 - x0 - .01, z1 - z0 - .01, ((x0 + x1) / 2, CL + .005, (z0 + z1) / 2), (pi / 2, 0, 0), QLT, bulge=.014)
for x in (-.59, .33): box(.075, .050, FAR - NEAR, (x, CL - .006, C), PAINT, PNT, r=.010, seg=2); [rivet((x + s * .024, CL - .031, z), (0, -1, 0), .0042, tint=PNT) for s in (-1, 1) for z in np.arange(-.74, 1.46, .062)]
box(2.70, .040, .070, (-.03, CL + .002, C), PAINT, PNT, r=.010, seg=2)
box(.24, .170, FAR - NEAR + .30, (1.285, CL - .030, C), PAINT, PNT, r=.022, seg=3)      # the frame between cabin and cockpit
for z in np.arange(-.70, 1.42, .075): rivet((1.1655, CL - .075, z), (-1, 0, 0), tint=PNT)
decal('exit', .27, (1.1635, CL - .062, -.18), (0, -pi / 2, 0)); 
def lamp(x, z):
    lathe([(.062, 0), (.066, -.006), (.066, -.020), (.054, -.030)], 24, (x, CL - .012, z), PAINT, PND); lathe([(.052, -.028), (.048, -.040), (.030, -.049), (.0001, -.052)], 20, (x, CL - .012, z), LAMP, (.30, .034, .022), solid=False, crease=80); [tube([(x + .054 * math.cos(a), CL - .040, z + .054 * math.sin(a)), (x, CL - .070, z), (x - .054 * math.cos(a), CL - .040, z - .054 * math.sin(a))], .0022, METAL, STL, n=5, sub=5) for a in (.4, 1.45, 2.5)]
lamp(-.13, .10); lamp(.76, .10)
def ics(p, rot):
    with at(p, rot): box(.150, .112, .060, (0, 0, .030), CRACKLE, (.045, .047, .043), r=.006, seg=2); decal('ics', .138, (0, 0, .0605)); [cyl(.011, .022, (x, -.066, .030), METAL, STL, n=10) for x in (-.04, .04)]
ics((-1.10, CL - .012, -.40), (pi / 2, 0, 0)); ics((1.02, CL - .012, .62), (pi / 2, 0, 0))
for k, (dz, rr) in enumerate(((0, .0075), (.014, .006), (.004, .005), (-.012, .0065))):     # wire bundle along the roof, laced and clipped
    tube([(-1.33, CL - .060 - .007 * (k % 2), -.655 + dz), (-.9, CL - .050 - .008 * (k % 2), -.665 + dz), (-.59, CL - .056 - .007 * (k % 2), -.655 + dz), (-.1, CL - .046 - .008 * (k % 2), -.662 + dz), (.33, CL - .056 - .007 * (k % 2), -.655 + dz), (.8, CL - .046, -.664 + dz), (1.18, CL - .056 - .007 * (k % 2), -.655 + dz)], rr, CRACKLE, [(.035, .035, .032), (.10, .10, .085), (.12, .03, .02), (.035, .035, .032)][k], n=7, sub=5)
for x in (-1.25, -.59, -.12, .33, .80, 1.14): box(.016, .030, .050, (x, CL - .053, -.655), METAL, STL, r=.005)

# ---------- aft end: the two crew wells with the transmission housing standing between them ----------
PY, PZ = -.56, .33      # how far the housing comes forward, half its width
for s in (-1, 1):
    zc = C + s * (PZ + (FAR - C)) / 2; w = FAR - C - PZ
    for y0, y1 in ((FL + .02, -.34), (-.33, CL - .01)): quilt(w - .01, y1 - y0, (AFT, (y0 + y1) / 2, zc), back(), QLT)
    for y0, y1 in ((FL + .02, -.34), (-.33, CL - .01)): quilt(PY - AFT - .05, y1 - y0, ((AFT + PY) / 2 - .02, (y0 + y1) / 2, C + s * PZ), (0, 0 if s > 0 else pi, 0), QLT)
    box(.034, CL - FL, .034, (PY - .004, (CL + FL) / 2, C + s * (PZ - .004)), PAINT, PNT, r=.012, seg=2); [rivet((PY + .013, y, C + s * (PZ - .004)), (1, 0, 0), tint=PNT) for y in np.arange(-1.15, .74, .08)]
quilt(2 * PZ - .04, .72, (PY, .37, C), back(), QLT)
box(.012, 1.20, 2 * PZ - .05, (PY + .002, -.585, C), PAINT, PNT, r=.004)      # access panel to the gearbox, on quarter-turn studs
for y in (-1.10, -.80, -.50, -.20): [lathe([(.013, 0), (.013, .003), (.004, .004), (.004, .002), (.0001, .002)], 12, (PY + .008, y, C + s * .27), METAL, STL, rot=(0, 0, -pi / 2)) for s in (-1, 1)]
decal('danger', .24, (PY + .0095, -.32, C), back())

# ---------- hung up in the near well ----------
wx = AFT + .020
TAPE = (.115, .125, .070)
def tape(x, y, a=0): box(.052, .021, .0012, (x, y, .0015), CANVAS, TAPE, r=0, rot=(0, 0, a))
with at((wx + .024, .575, -.440), back()):
    decal('pennant', .42, rot=(0, 0, -.07), fn=lambda x, y: (x, y * (1 - (x + .21) / .42 * .86), .005 * math.sin(x * 24) + .003), nu=10); tape(-.200, .100, .5); tape(-.205, -.062, -.6); tape(.185, -.006, .1)
def pinned(name, w, y, z, a, curl=.010, h=0):
    with at((wx + .014, y, z), back()):
        with at((0, 0, 0), (0, 0, a)): decal(name, w, fn=lambda x, yy: (x, yy, curl * (max(0, -yy / w) ** 2 * 1.6 + (x / w) ** 2)), nu=4, nv=4); tape(.004, h or w * .58, .08)
pinned('calendar', .205, .285, -.575, -.035, h=.128); pinned('home', .142, .385, -.385, .10); pinned('bass', .142, .195, -.392, -.07)
# the days still to come, crossed off one a sortie: the game shows them in turn. Same grid as the calendar in decals.py
for k in range(8):
    i = 19 + k; c, r_ = (i + 2) % 7, (i + 2) // 7; s_ = .205 / 260; px, py = (8 + c * 35 + 17.5 - 130) * s_, (165 - (78 + r_ * 48 + 27)) * s_
    with group(f'day_{k}'), at((wx + .0165, .285, -.575), back()), at((0, 0, 0), (0, 0, -.035)): [box(.0275, .0030, .0004, (px, py, .010 * (max(0, -py / .205) ** 2 * 1.6 + (px / .205) ** 2)), CARD, (.30, .012, .008), r=0, rot=(0, 0, a + .12 * math.sin(k * 5 + a))) for a in (.80, -.80)]
with at((wx + .012, .075, -.555), back()): decal('tally', .20, rot=(0, 0, .05))
def helmet(p, rot):
    """steel pot in its cloth cover, band round it, smokes and a lighter tucked in the band"""
    with at(p, rot):
        q = lambda t: ((.128 + .010 * math.exp(-((t - 1.50) / .12) ** 2)) * math.sin(t) ** .92, .150 * math.cos(t)); T = np.linspace(.001, 1.62, 13); pr = [(max(1e-5, q(t)[0]), q(t)[1]) for t in T]
        with at((0, 0, 0), (0, 0, 0), (.93, 1, 1.08)):
            lathe(pr[::-1], 30, (0, 0, 0), CANVAS, (.120, .118, .066), crease=80); lathe([(pr[-1][0] + .004, pr[-1][1] - .003), (pr[-1][0] + .004, pr[-1][1] + .003), (pr[-1][0] - .004, pr[-1][1] + .004)], 30, (0, 0, 0), METAL, (.07, .075, .04), crease=80)
            lathe([(.1275, .024), (.1300, .024), (.1255, .052), (.1230, .052)], 30, (0, 0, 0), CANVAS, (.045, .050, .026), crease=60)
            g = lambda x, y: ((lambda th, t: (math.sin(th) * (q(t)[0] + .0010), q(t)[1] * 1.006, math.cos(th) * (q(t)[0] + .0010)))(x * 2 * pi, 1.60 - (y + .5) * 1.42)); decal('helmet', 1, h=1, fn=g, nu=44, nv=12)
        with at((.104, .040, .082), (-.16, .90, .10)): box(.054, .084, .020, (0, .012, 0), CARD, WHT, r=.002); decal('smokes', .052, (0, .012, .0106)); [cyl(.0039, .030, (x, .062 + q_, .002), CARD, (.72, .70, .64), n=8) for x, q_ in ((-.014, .003), (-.004, .007), (.007, 0))]
        with at((-.105, .040, .084), (-.16, -.90, -.08)): box(.036, .052, .012, (0, .004, 0), METAL, (.50, .50, .48), r=.004, seg=2); box(.0364, .0012, .0124, (0, .012, 0), CRACKLE, BLK, r=0)
        strap([(-.118, -.012, .02), (-.10, -.085, .045), (-.02, -.135, .06), (.05, -.125, .055), (.110, -.055, .03), (.118, -.012, .02)], .015, .0018, CANVAS, OD, sub=5); box(.022, .018, .006, (-.02, -.135, .062), METAL, STL, r=.002)
helmet((AFT + .135, .210, -.180), (.42, pi / 2 - .06, 0)); tube([(AFT + .01, .43, -.180), (AFT + .055, .435, -.180), (AFT + .065, .385, -.180)], .005, METAL, STL, n=7)
def m16(p, rot):
    """nose up, seen from its left side: +x is toward the top of the gun"""
    with at(p, rot):
        bk = (.026, .027, .027)
        prism([(-.030, -.125), (.018, -.115), (.026, .02), (.026, .115), (-.004, .118), (-.010, .040), (-.030, -.02)], .030, (0, 0, 0), METAL, (.050, .051, .054), r=.004); prism([(-.050, -.40), (.016, -.40), (.020, -.120), (-.018, -.128)], .036, (0, 0, 0), CRACKLE, bk, r=.010, seg=2); box(.072, .008, .038, (-.017, -.404, 0), CRACKLE, BLK, r=.003)
        prism([(-.012, .118), (.034, .118), (.030, .40), (-.002, .40)], .050, (0, 0, 0), CRACKLE, bk, r=.014, seg=2); [cyl(.0045, .008, (.013, y, .0225), CRACKLE, (.004, .004, .004), n=6, rot=(pi / 2, 0, 0)) for y in np.arange(.15, .39, .032)]
        cyl(.0095, .20, (.012, .485, 0), METAL, (.06, .06, .062), n=10); lathe([(.011, 0), (.011, .040), (.0075, .046), (.0075, .050)], 10, (.012, .575, 0), METAL, (.05, .05, .05)); prism([(.018, .405), (.022, .405), (.062, .425), (.066, .440), (.020, .450)], .010, (0, 0, 0), METAL, (.05, .05, .052), r=.002)
        prism([(.026, -.055), (.040, -.045), (.058, -.040), (.062, .085), (.050, .090), (.046, -.020), (.034, -.012), (.034, .075), (.026, .080)], .012, (0, 0, 0), METAL, (.045, .046, .048), r=.002)      # carrying handle
        prism([(-.030, -.105), (-.030, -.070), (-.105, -.098), (-.112, -.128)], .026, (0, 0, 0), CRACKLE, bk, r=.006, seg=2); prism([(-.010, .040), (-.010, .098), (-.135, .108), (-.135, .050)], .022, (0, 0, 0), METAL, (.070, .072, .075), r=.003); tube([(-.030, -.068, 0), (-.060, -.050, 0), (-.058, -.005, 0), (-.026, .010, 0)], .0025, METAL, (.05, .05, .05), n=6); box(.004, .070, .020, (.0, .045, .016), METAL, (.08, .08, .082), r=.002)
        strap([(-.036, -.37, .010), (-.075, -.20, .030), (-.060, .05, .036), (-.030, .30, .026), (.010, .412, .006)], .026, .002, CANVAS, OD, up=(0, 0, 1), sub=6)
m16((AFT + .055, -.62, -.125), (0, pi / 2, 0))
for y in (-.93, -.28): box(.040, .030, .10, (AFT + .035, y, -.118), METAL, (.10, .11, .08), r=.006); strap([(AFT + .055, y, -.170), (AFT + .088, y, -.150), (AFT + .090, y, -.095), (AFT + .055, y, -.066)], .022, .002, CANVAS, ODD, up=(0, 1, 0))
with at((AFT + .022, -.135, -.330), back(-.015)):      # first aid pouch
    box(.235, .155, .062, (0, 0, .032), CANVAS, (.108, .112, .050), r=.016, seg=3); decal('firstaid', .165, (0, -.008, .0645)); tube([(-.105, .062, .056), (0, .064, .060), (.105, .062, .056), (.112, 0, .050)], .003, METAL, ALU, n=6); box(.010, .024, .004, (.112, -.012, .052), METAL, ALU, r=.001); [box(.028, .190, .004, (x, 0, .003), CANVAS, OD, r=.001) for x in (-.09, .09)]

# smoke grenades on a wire beside the aft post
def smoke(p, tint, a):
    with at(p, (0, a, .05)):
        lathe([(.026, -.058), (.0300, -.055), (.0300, .052), (.0270, .057), (.0120, .060)], 18, (0, 0, 0), PAINT, (.10, .112, .070)); lathe([(.0304, .034), (.0304, .0525), (.0274, .0578), (.0122, .0608)], 18, (0, 0, 0), PAINT, tint, solid=False); lathe([(.012, .058), (.012, .070), (.009, .072), (.009, .092), (.006, .095)], 12, (0, 0, 0), METAL, (.24, .25, .20))
        strap([(0, .094, .002), (0, .092, .020), (0, .070, .034), (0, .020, .036), (0, -.020, .035)], .014, .0018, METAL, (.20, .21, .15), up=(1, 0, 0)); tube([(-.012 + .013 * math.cos(t), .088 + .013 * math.sin(t), -.012) for t in np.linspace(0, 2 * pi, 11)], .0014, METAL, STL, n=5, sub=1)
tube([(-1.268, .56, -.742), (-1.264, .10, -.734), (-1.268, -.34, -.742)], .0028, METAL, STL, n=6)
for y, t, a in ((.36, (.24, .040, .30), .5), (.20, YEL, .9), (.04, RED, .3), (-.12, (.05, .22, .06), .8)): smoke((-1.262, y, -.700), t, a + .6); tube([(-1.266, y + .085, -.738), (-1.262, y + .092, -.71)], .003, METAL, STL, n=5, sub=2)

# ---------- on the floor of the well ----------
def can(p, a, name='ammo', lid=True):
    with at(p, (0, a, 0)):
        w, h, d = .280, .180, .102; box(w, h, d, (0, h / 2, 0), PAINT, OD, r=.006, seg=2); 
        for s in (-1, 1): box(w - .05, h - .055, .004, (0, h / 2 - .006, s * (d / 2 + .0005)), PAINT, tuple(c * .93 for c in OD), r=.0018); decal(name, .165, (0, h / 2 - .008, s * (d / 2 + .0032)), (0, 0 if s > 0 else pi, 0))
        for y in (.012, h - .020): box(w + .004, .006, d + .004, (0, y, 0), PAINT, OD, r=.0025)
        if lid: box(w + .010, .018, d + .012, (0, h + .006, 0), PAINT, OD, r=.006, seg=2); box(w - .06, .004, d - .05, (0, h + .015, 0), PAINT, ODD, r=.0018); tube([(-.052, h + .015, 0), (-.050, h + .030, 0), (0, h + .034, 0), (.050, h + .030, 0), (.052, h + .015, 0)], .0042, METAL, STL, n=7, sub=4)
        box(.006, .060, .050, (w / 2 + .006, h - .022, 0), METAL, (.12, .13, .075), r=.002); tube([(w / 2 + .010, h - .050, -.022), (w / 2 + .014, h - .062, 0), (w / 2 + .010, h - .050, .022)], .0028, METAL, STL, n=6)
can((-1.17, FL + .002, -.665), .03); can((-1.17, FL + .002, -.535), -.04); can((-1.16, FL + .002, -.405), .02); can((-1.165, FL + .205, -.60), -.05); can((-1.18, FL + .205, -.475), .06); can((-.87, FL + .002, -.61), .20)
top = FL + .205 + .196
with at((-1.085, top, -.590), (0, .35, 0)):      # C-ration tin for the butts
    lathe([(.036, 0), (.0375, .002), (.0375, .028), (.0385, .030), (.0385, .032), (.0360, .032), (.0355, .004), (.0001, .003)], 26, (0, 0, 0), METAL, (.32, .28, .16)); lathe([(.0350, .010), (.0001, .016)], 14, (0, 0, 0), CARD, (.10, .095, .09), solid=False)
    for x, z, a, b in ((.008, .010, .5, 1.0), (-.012, .004, 2.4, 1.15), (.004, -.014, 4.0, .9), (.014, -.006, 5.4, 1.2)): cyl(.0039, .022, (x, .021, z), CARD, (.62, .36, .16), n=8, rot=(b, a, 0)); cyl(.0040, .006, (x + .010 * math.sin(a), .027, z + .010 * math.cos(a)), CARD, WHT, n=8, rot=(b, a, 0))
with at((-1.225, top + .001, -.540), (0, .25, 0)): box(.078, .012, .112, (0, .006, 0), CARD, (.05, .06, .045), r=.002); decal('testament', .076, (0, .0125, 0), (-pi / 2, pi / 2 - pi / 2, 0), h=.108)
with at((-.90, FL + .199, -.605), (0, 1.25, 0)):       # a paperback with a letter for a bookmark, and a losing hand of cards
    box(.105, .020, .168, (0, .010, 0), CARD, (.60, .56, .44), r=.002); decal('book', .107, (0, .0206, 0), (-pi / 2, 0, 0), h=.170); box(.066, .0008, .105, (.022, .012, -.062), CARD, WHT, r=0, rot=(0, .12, 0))
for k in range(5):
    with at((-.700 + .006 * (k - 2) ** 2, FL + .0040 + .0012 * k, -.175 - .036 * (k - 2)), (0, 1.25 - .20 * (k - 2), 0)): decal(f'card{k}', .064, rot=(-pi / 2, 0, 0))
def jerry(p, a):
    with at(p, (0, a, 0)):
        box(.345, .455, .165, (0, .228, 0), PAINT, OD, r=.034, seg=3)
        for s in (-1, 1):
            for q in (.70, -.70): box(.030, .37, .009, (0, .200, s * .0825), PAINT, OD, r=.0044, seg=2, rot=(0, 0, q))
            decal('water', .20, (0, .385, s * .0835 + s * .0005), (0, 0 if s > 0 else pi, 0))
        for z in (-.048, 0, .048): tube([(-.075, .452, z), (-.070, .487, z), (.05, .487, z), (.056, .452, z)], .0085, PAINT, OD, n=8, sub=4)
        lathe([(.030, 0), (.034, .010), (.034, .034), (.028, .040), (.0001, .042)], 16, (.120, .448, 0), PAINT, ODD, rot=(0, 0, -.35))
jerry((-1.10, FL + .001, -.165), pi / 2 + .06)

# ---------- forward post: extinguisher, the M79 on its sling with a bandolier of rounds ----------
with at((1.245, -.98, NEAR + .080)):
    lathe([(.050, -.150), (.056, -.144), (.056, .100), (.050, .125), (.026, .146), (.016, .150), (.016, .170)], 22, (0, 0, 0), PAINT, RED, crease=50); decal('extin', .080, fn=lambda x, y: (.0568 * math.sin(x / .0565), y, .0568 * math.cos(x / .0565)), nu=8, rot=(0, .15 - pi / 2 + .9, 0)); box(.020, .030, .040, (0, .180, 0), METAL, STL, r=.004); strap([(0, .196, -.018), (0, .205, .02), (0, .196, .075)], .016, .003, METAL, BLK, up=(1, 0, 0)); strap([(0, .175, .01), (0, .180, .04), (0, .168, .078)], .014, .003, METAL, BLK, up=(1, 0, 0)); tube([(0, .172, -.02), (-.03, .15, -.045), (-.058, .06, -.045), (-.060, -.06, -.03)], .007, CRACKLE, BLK, n=8); [lathe([(.0585, y), (.0585, y + .018)], 22, (0, 0, 0), METAL, STL, crease=60, solid=False) for y in (-.10, .06)]
def m79(p, rot):
    """muzzle down"""
    with at(p, rot):
        lathe([(.0225, -.355), (.0245, -.352), (.0245, -.02), (.0260, -.015), (.0260, .030)], 20, (0, 0, 0), METAL, (.115, .120, .122), crease=50); lathe([(.0205, -.354), (.0195, -.20)], 16, (0, 0, 0), CRACKLE, (.004, .004, .004), solid=False); prism([(-.020, -.02), (.034, -.02), (.038, .055), (.026, .125), (-.022, .110)], .036, (0, 0, 0), METAL, (.095, .098, .10), r=.006, seg=2)
        prism([(.020, .085), (.036, .080), (.056, .175), (.088, .37), (-.030, .37), (-.008, .20), (-.020, .110)], .042, (0, 0, 0), WOOD, (.17, .078, .034), r=.013, seg=3); prism([(.090, .368), (-.032, .368), (-.032, .386), (.092, .386)], .044, (0, 0, 0), CRACKLE, BLK, r=.005); prism([(.020, -.225), (.050, -.215), (.052, -.03), (.022, -.03)], .046, (0, 0, 0), WOOD, (.17, .078, .034), r=.013, seg=3)
        prism([(-.026, -.085), (-.075, -.095), (-.078, -.105), (-.026, -.118)], .022, (0, 0, 0), METAL, (.10, .10, .10), r=.003); tube([(.032, .035, 0), (.058, .050, 0), (.062, .095, 0), (.038, .118, 0)], .0030, METAL, (.09, .09, .09), n=6)
        strap([(.045, -.20, .024), (.09, -.05, .04), (.105, .14, .04), (.085, .30, .028)], .026, .002, CANVAS, OD, up=(0, 0, 1))
m79((1.238, -.245, NEAR + .055), (0, -pi / 2 - .35, .06)); tube([(1.250, .235, NEAR - .01), (1.246, .235, NEAR + .055), (1.246, .260, NEAR + .062)], .0055, METAL, STL, n=7)
with group('swing_belt'):      # a bandolier over the same hook: a limp cloth strip with sewn pockets. Its pivot is the hook
    N = NEAR; q = [(1.225, -.33, N + .060), (1.232, -.10, N + .050), (1.240, .12, N + .050), (1.246, .238, N + .058), (1.243, .20, N + .078), (1.236, .06, N + .092), (1.226, -.14, N + .102), (1.215, -.42, N + .100)]
    strap(q, .108, .0028, CANVAS, OD, up=(0, 0, 1), sub=7)
    for i, y in enumerate(np.linspace(.055, -.375, 6)):
        z = float(np.interp(-y, [-.06, .14, .42], [N + .094, N + .104, N + .102])); x = float(np.interp(-y, [-.06, .14, .42], [1.236, 1.226, 1.215])); a = .05 * math.sin(i * 2.4)
        with at((x, y, z), (0, 0, a)):
            box(.082, .058, .032, (.004, 0, .016), CANVAS, tuple(c * (1.06 + .05 * (i % 2)) for c in OD), r=.013, seg=3); box(.004, .062, .003, (.044, 0, .010), CANVAS, ODD, r=.001); lathe([(.0205, -.004), (.0205, .008), (.0170, .024), (.0095, .035), (.0001, .038)], 14, (.047, 0, .017), METAL, (.50, .34, .09), rot=(0, 0, -pi / 2), crease=60)
with group('swing_tags'):      # two dog tags and a St Christopher's cousin: a P-38 can opener
    for q in ((-.012, .006), (.012, .004)): tube([(1.170, .672, NEAR + .085), (1.160 + q[0], .52, NEAR + .092 + q[1]), (1.156 + q[0] * .3, .345, NEAR + .094 + q[1])], .0018, METAL, STL, n=5)
    for a, z in ((.10, 0), (-.16, .005)): prism([(.0215 * math.cos(t), .0165 * math.sin(t) + (.021 if math.sin(t) > 0 else -.021)) for t in np.linspace(.01, 2 * pi - .25, 16)], .0020, (1.158 + a * .03, .308, NEAR + .096 + z), METAL, (.62, .62, .60), r=.0006, rot=(0, -.9, a))
with group('swing_radio'):     # somebody's transistor, on a hook by its strap
    X, Z = AFT + .055, -.560
    box(.150, .092, .038, (X, -.085, Z), CRACKLE, (.030, .030, .034), r=.007, seg=2, rot=back()); decal('radio', .140, (X + .0197, -.085, Z), back()); strap([(X, -.045, Z + .070), (X - .006, .012, Z + .045), (X - .012, .040, Z), (X - .006, .012, Z - .045), (X, -.045, Z - .070)], .010, .002, CRACKLE, (.05, .03, .02), up=(1, 0, 0), sub=6); tube([(X, -.042, Z - .064), (X + .010, .060, Z - .090), (X + .018, .150, Z - .106)], .0017, METAL, ALU, n=6, sub=2); ball(.0035, (X + .018, .152, Z - .106), METAL, ALU, n=6, m=4)
tube([(AFT + .01, .036, -.560), (AFT + .046, .034, -.560), (AFT + .050, .052, -.560)], .004, METAL, STL, n=6)
for k, x in enumerate((-.62, .60)):      # safety straps hooked to the grab rail
    with group(f'swing_strap{k}'):
        z = NEAR + .085; L = .30 + .10 * k; strap([(x, .704, z), (x + .008, .68, z + .012), (x + .006, .690 - L * .5, z + .014), (x + .002, .690 - L, z + .010)], .044, .0026, CANVAS, (.20, .19, .12), up=(.7, 0, .714), sub=6); strap([(x, .704, z), (x - .004, .68, z - .012), (x - .002, .690 - L * .28, z - .006), (x + .004, .690 - L * .34, z + .010)], .044, .0026, CANVAS, (.20, .19, .12), up=(.7, 0, .714), sub=6); box(.056, .030, .012, (x + .005, .690 - L * .36, z + .012), METAL, STL, r=.004, rot=(0, .775, 0)); box(.058, .046, .014, (x + .002, .690 - L - .016, z + .010), METAL, (.40, .40, .38), r=.006, seg=2, rot=(0, .775, 0)); tube([(x - .018, .690 - L - .040, z + .01), (x - .016, .690 - L - .072, z + .01), (x + .016, .690 - L - .072, z + .01), (x + .020, .690 - L - .040, z + .01)], .004, METAL, ALU, n=7, sub=4)

# ---------- far side: rations and water lashed down ----------
def carton(p, a, name, o=False):
    with at(p, (0, a, 0)):
        w, h, d = .40, .20, .25; box(w, h, d, (0, h / 2, 0), CARD, (.36, .235, .125), r=.004)
        decal(name, .33, (0, h / 2, d / 2 + .0012)); decal(name, .33, (0, h / 2, -d / 2 - .0012), (0, pi, 0)); decal('meal2', .24, (-w / 2 - .0012, h / 2, 0), (0, -pi / 2, 0), h=.15); box(w + .001, .001, .050, (0, h + .0008, 0), CARD, (.42, .30, .17), r=0)
        for x in (-.12, .12): box(.010, h + .003, d + .003, (x, h / 2, 0), METAL, (.10, .10, .095), r=.001)
carton((.98, FL + .002, 1.24), -pi / 2 + .05, 'meal'); carton((.985, FL + .204, 1.23), -pi / 2 - .06, 'meal'); carton((.68, FL + .002, 1.25), -pi / 2 - .04, 'meal2'); carton((.99, FL + .406, 1.235), -pi / 2 + .10, 'meal2')
jerry((.40, FL + .001, 1.28), .10); 
strap([(.98, FL + .01, .92), (.98, FL + .35, 1.005), (.985, FL + .606, 1.02), (.985, FL + .612, 1.24), (.98, FL + .606, 1.45), (.98, FL + .01, 1.455)], .045, .003, CANVAS, (.20, .19, .12), up=(1, 0, 0), sub=6)
can((.66, FL + .204, 1.24), .1, 'm79')

# ---------- the pilots' armoured seats ----------
def seat(z, me):
    with at((1.45, 0, z)):
        w = .25; prism([(-w, -.84), (w, -.84), (w, -.19), (w - .05, -.085), (.10, -.045), (-.10, -.045), (-w + .05, -.085), (-w, -.19)], .030, (.020, 0, 0), PAINT, SEAT, r=.012, seg=3, rot=(0, pi / 2, 0)); tube([(.018, y, q) for q, y in ((-w, -.80), (-w, -.19), (-w + .05, -.085), (-.10, -.045), (.10, -.045), (w - .05, -.085), (w, -.19), (w, -.80))], .017, PAINT, tuple(c * 1.22 for c in SEAT), n=10, sub=6)
        for y in (-.52, -.36): box(.010, .016, .40, (.0035, y, 0), PAINT, tuple(c * .92 for c in SEAT), r=.004, seg=2)
        box(.075, .56, .42, (.072, -.36, 0), CANVAS, (.105, .108, .055), r=.03, seg=3); box(.055, .075, .30, (.058, -.050, 0), CANVAS, (.125, .125, .065), r=.024, seg=3)
        for s in (-1, 1): prism([(0, -.84), (.36, -.84), (.36, -.50), (.12, -.40), (.10, -.10), (.05, -.05), (0, -.05)], .024, (.02, 0, s * (w + .008)), PAINT, SEAT, r=.008, seg=2); prism([(.02, -.34), (.30, -.34), (.30, -.06), (.24, 0), (.02, 0)], .022, (.05, 0, s * (w + .038)), PAINT, tuple(c * 1.08 for c in SEAT), r=.008, seg=2) if s * me < 0 else None
        for y in (-.80, -.62, -.32, -.12): [bolt((.004, y, s * .215), (-1, 0, 0), .0075) for s in (-1, 1)]
        for s in (-1, 1): tube([(-.012, FL + .10, s * .19), (-.012, -.60, s * .19), (-.012, -.20, s * .17), (-.012, -.155, s * .12), (-.012, -.155, 0)], .013, PAINT, PND, n=10, sub=5)
        box(.050, .040, .36, (.0, -.62, 0), PAINT, PND, r=.008, seg=2); box(.046, .075, .115, (-.024, -.30, 0), METAL, (.13, .14, .11), r=.010, seg=2); cyl(.034, .070, (-.050, -.30, 0), METAL, STL, n=16, rot=(pi / 2, 0, 0)); strap([(-.050, -.27, 0), (-.020, -.15, 0), (-.012, -.06, 0), (.010, -.018, 0), (.060, -.002, 0), (.105, -.05, 0)], .046, .003, CANVAS, (.20, .19, .12), up=(0, 0, 1))
        decal('plate', .085, (.0036, -.70, .10), (0, -pi / 2, 0)); box(.42, .13, .46, (.22, -.86, 0), PAINT, PND, r=.02, seg=2); box(.36, .080, .42, (.24, -.77, 0), CANVAS, (.07, .075, .04), r=.03, seg=3)
        for s in (-1, 1): box(.70, .030, .040, (.24, FL + .018, s * .20), METAL, STL, r=.005); [cyl(.014, .22, (x, FL + .12, s * .20), PAINT, PND, n=8) for x in (.04, .40)]
        if me > 0:      # what hangs behind the near seat: a map pouch and a canteen
            with at((-.004, -.46, -.115), (0, -pi / 2, .03)): box(.180, .225, .030, (0, 0, .018), CANVAS, OD, r=.010, seg=2); box(.184, .090, .008, (0, .072, .036), CANVAS, tuple(c * 1.15 for c in OD), r=.004); box(.022, .060, .004, (0, .030, .041), CANVAS, ODD, r=.001); lathe([(.008, 0), (.008, .003), (.004, .005)], 10, (0, .012, .043), METAL, (.10, .10, .07), rot=(pi / 2, 0, 0)); [box(.110, .150, .0015, (x, .062, .016), CARD, WHT, r=0, rot=(0, 0, a)) for x, a in ((-.02, .05), (.025, -.06))]
            with at((-.030, -.44, .130), (0, -pi / 2, -.05)): lathe([(.030, -.090), (.052, -.080), (.060, -.03), (.058, .040), (.042, .075), (.020, .084), (.020, .092)], 18, (0, 0, .012), CANVAS, OD, crease=60); lathe([(.0185, .090), (.0185, .112), (.016, .115)], 12, (0, 0, .012), CRACKLE, BLK); strap([(0, .10, .010), (-.01, .17, -.004), (.012, .285, -.010)], .022, .002, CANVAS, OD, up=(1, 0, 0))
seat(C - .53, 1); seat(C + .53, -1)

# ---------- cockpit ----------
box(.95, .52, .27, (2.10, FL + .26, C), CRACKLE, (.036, .038, .035), r=.012, seg=2); decal('radios', .235, (2.12, FL + .5212, C), (-pi / 2, -pi / 2, 0), h=.60, tint=(1, 1, 1), sf=GLOW)
box(.02, .30, .20, (1.622, FL + .30, C), PAINT, PND, r=.004); decal('plate', .09, (1.611, FL + .36, C), (0, -pi / 2, 0)); [bolt((1.612, FL + y, C + s * .085), (-1, 0, 0), .006) for y in (.17, .43) for s in (-1, 1)]
box(.16, .34, .62, (2.60, -.74, C), CRACKLE, (.024, .025, .024), r=.01)      # what the pedestal and the panel both bolt to
# instrument panel under its hood
with at((2.54, -.355, C), (0, -pi / 2, 0)):
    with at((0, 0, 0), (-.10, 0, 0)): box(1.50, .56, .05, (0, 0, -.026), CRACKLE, (.030, .031, .030), r=.012, seg=2); decal('panel', 1.44, (0, .005, .0002), sf=GLOW); [tube([(x - .06 * s, .252 - .0, .006), (x, .262, .02), (x + .06 * s, .252, .006)], .006, CRACKLE, BLK, n=6) for x in (-.52, 0, .52) for s in (1,)]
hood = lambda u, v: (2.40 + .52 * v, -.062 + .045 * math.sin(min(1, v * 1.3) * pi * .6) - .085 * v * v - .055 * abs(2 * u - 1) ** 5, C + .78 - 1.56 * u)
grid(hood, 28, 8, CRACKLE, (.026, .027, .025), uvf=lambda u, v: (u * 1.56, v * .55)); grid(lambda u, v: (lambda p: (p[0] + .004, p[1] - .012, p[2]))(hood(1 - u, v)), 28, 8, CRACKLE, (.016, .016, .015), uvf=lambda u, v: (u * 1.56, v * .55)); tube([hood(u, 0) for u in np.linspace(0, 1, 15)], .010, CRACKLE, BLK, n=8, sub=2)
with at((2.50, -.008, C - .035), (0, .45, 0), 1.45):      # nodding dog on the hood: the body here, the head on its own spring
    fur = (.40, .235, .10); ball(.030, (0, .024, 0), CARD, fur, k=(1.45, .95, .95)); [ball(.0115, (x, .012, z), CARD, fur, n=8, m=6, k=(1, 1.5, 1)) for x in (-.030, .030) for z in (-.017, .017)]; tube([(.042, .030, 0), (.056, .042, 0), (.060, .058, 0)], .0055, CARD, fur, n=6); lathe([(.019, .046), (.020, .050), (.019, .054)], 12, (-.034, -.006, 0), CRACKLE, (.30, .03, .02), crease=60)
    with group('swing_dog'):
        with at((-.044, .058, 0)): ball(.023, (0, 0, 0), CARD, fur, k=(1.05, 1, 1)); ball(.013, (-.021, -.006, 0), CARD, (.52, .36, .20), k=(1.2, .85, 1)); ball(.0045, (-.036, -.002, 0), CRACKLE, BLK, n=7, m=5); [ball(.0035, (-.018, .009, s * .0105), CRACKLE, BLK, n=6, m=4) for s in (-1, 1)]; [ball(.012, (.006, .000, s * .023), CARD, (.24, .125, .05), n=8, m=6, k=(.8, 1.7, .45), rot=(s * -.25, 0, 0)) for s in (-1, 1)]
# overhead switches
with at((1.86, .640, C), (0, 0, .10)): box(.66, .070, .39, (0, .036, 0), CRACKLE, (.034, .035, .033), r=.010, seg=2); decal('overhead', .36, (0, -.0002, 0), (pi / 2, -pi / 2, 0), h=.60, sf=GLOW)
# standby compass on the middle post, and the sticks
with at((2.36, .335, C)): box(.075, .068, .072, (0, 0, 0), CRACKLE, BLK, r=.016, seg=3); grid(lambda u, v: (-.0385, (v - .5) * .034, (u - .5) * .050), 1, 1, PAINT, (.50, .48, .36)); tube([(.02, .03, 0), (.04, .09, 0)], .006, METAL, STL, n=6, sub=2)
for z in (C - .53, C + .53): tube([(2.12, FL + .02, z), (2.10, -.92, z), (2.03, -.70, z), (2.02, -.58, z)], .013, METAL, BLK, n=9); lathe([(.016, 0), (.020, .02), (.018, .07), (.024, .10), (.018, .118)], 12, (2.018, -.60, z), CRACKLE, BLK, crease=60); tube([(1.62, -.92, z - .30), (1.95, -.80, z - .30)], .015, METAL, BLK, n=9, sub=2)

# cockpit walls: a shell with windows cut through it
def shell():
    #      x     half width, top, bottom, squareness
    K = np.array([(1.30, 1.245, .775, -1.225, 9), (1.70, 1.235, .770, -1.225, 8), (1.98, 1.20, .735, -1.225, 6.5), (2.20, 1.14, .600, -1.22, 5.5), (2.45, 1.05, .365, -1.21, 4.6), (2.70, .93, .080, -1.18, 4.0), (2.95, .77, -.150, -1.12, 3.4), (3.20, .56, -.37, -1.02, 2.9), (3.40, .27, -.56, -.88, 2.5)]); T = np.linspace(0, 1, 34); X = np.interp(T, np.linspace(0, 1, len(K)), K[:, 0])
    from scipy.interpolate import PchipInterpolator as PI; f = [PI(K[:, 0], K[:, i]) for i in range(1, 5)]; n = 72
    def skin(off): return [[(x, (f[1](x) + f[2](x)) / 2 + np.sign(math.sin(a)) * abs(math.sin(a)) ** (2 / f[3](x)) * ((f[1](x) - f[2](x)) / 2 + off), C + np.sign(math.cos(a)) * abs(math.cos(a)) ** (2 / f[3](x)) * (f[0](x) + off)) for a in np.arange(n) / n * 2 * pi] for x in X]
    # panes: one skin inside the thickness of the cockpit wall, so it only shows where a window is cut
    g_ = skin(.015)[1:-4]
    with group('glass'): add([p for q in g_ for p in q], [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(len(g_) - 1) for j in [*range(n // 2 + 4), *range(n - 4, n)]], LAMP, (1, 1, 1), crease=80, solid=False)
    A, B = skin(0), skin(.030); V = [p for r in A + B for p in r]; m, F = len(X), []
    for i in range(m - 1):
        for j in range(n): a, b, c, d = i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j; o = m * n; F += [(a, b, c, d), (o + a, o + d, o + c, o + b)]
    for j in range(n): a, b = j, (j + 1) % n; F += [(a, m * n + a, m * n + b, b)]; a, b = (m - 1) * n + j, (m - 1) * n + (j + 1) % n; F += [(a, b, m * n + b, m * n + a)]
    me = bpy.data.meshes.new('shell'); me.from_pydata([tuple(map(float, p)) for p in V], [], F); me.update(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new('shell', me); bpy.context.scene.collection.objects.link(ob)
    def rounded(P, r):
        o = []; k = len(P)
        for i in range(k):
            p, a, b = np.array(P[i]), np.array(P[i - 1]), np.array(P[(i + 1) % k]); u, v = (a - p) / np.linalg.norm(a - p), (b - p) / np.linalg.norm(b - p)
            for t in np.linspace(0, 1, 6): o.append((1 - t) ** 2 * (p + u * r) + 2 * t * (1 - t) * p + t * t * (p + v * r))
        return o
    cuts = []
    def cut(P, r, place):
        bm = bmesh.new(); Q = rounded(P, r); lo = [bm.verts.new(place(x, y, 0)) for x, y in Q]; hi = [bm.verts.new(place(x, y, 1)) for x, y in Q]; k = len(Q); bm.faces.new(lo); bm.faces.new(hi[::-1]); [bm.faces.new((lo[i], hi[i], hi[(i + 1) % k], lo[(i + 1) % k])) for i in range(k)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); e = bpy.data.meshes.new('c'); bm.to_mesh(e); bm.free(); o = bpy.data.objects.new('c', e); bpy.context.scene.collection.objects.link(o); cuts.append(o)
    for s in (-1, 1):
        cut([(1.42, -.40), (2.10, -.40), (2.10, .52), (1.98, .61), (1.42, .64)], .07, lambda x, y, t, s=s: (x, y, C + s * (.72 + .7 * t)))       # door window
        cut([(2.18, -.38), (2.56, -.34), (2.50, .06), (2.18, .44)], .06, lambda x, y, t, s=s: (x, y, C + s * (.72 + .7 * t)))                   # quarter light
        cut([(1.97, .055), (2.76, .055), (2.68, .80), (2.18, 1.03), (1.97, 1.03)], .07, lambda x, z, t, s=s: (x, -.20 + 1.3 * t, C + s * z))      # windscreen
        cut([(1.44, .24), (1.88, .24), (1.88, 1.05), (1.44, 1.05)], .08, lambda x, z, t, s=s: (x, .55 + .5 * t, C + s * z))                      # roof light
        cut([(-1.00, .20), (-1.00, .66), (-.72, .62), (-.66, .20)], .07, lambda y, z, t, s=s: (2.62 + 1.2 * t, y, C + s * z))                    # chin window
    V, F = None, None
    for c in cuts:      # one at a time, so a bad cut shows itself
        q = ob.modifiers.new('b', 'BOOLEAN'); q.operation = 'DIFFERENCE'; q.solver = 'EXACT'; q.object = c; bpy.context.view_layer.update(); e = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); ob.modifiers.clear()
        if len(e.polygons) < 100: print('a window cut failed'); continue
        ob.data = e
    e = ob.data; V = [tuple(v.co) for v in e.vertices]; F = [tuple(p.vertices) for p in e.polygons]
    for c in cuts: bpy.data.objects.remove(c)
    bpy.data.objects.remove(ob); print('cockpit shell', len(F), 'faces'); add(V, F, PAINT, PNT, crease=32)
with group('shell'):
    shell()
    box(.030, 1.70, .055, (0, 0, 0), PAINT, PND, r=.008, seg=2, rot=(0, 0, 0)) if False else None
    tube([(2.02, .690, C), (2.22, .560, C), (2.45, .335, C), (2.72, .035, C)], .022, PAINT, PND, n=10)       # middle post
    # door linings: pull handles and a jettison lever
    for s in (-1, 1): z = C + s * 1.215; box(.62, .20, .02, (1.78, -.72, z), PAINT, PND, r=.02, seg=2); tube([(1.60, -.50, z - s * .01), (1.61, -.49, z - s * .05), (1.80, -.49, z - s * .05), (1.81, -.50, z - s * .01)], .010, METAL, STL, n=8, sub=3); box(.018, .10, .010, (2.14, .10, z - s * .035), PAINT, YEL, r=.003)
    grid(lambda u, v: (1.32 + 1.75 * u, FL + .004, C + 1.20 - 2.40 * v), 10, 10, FLOOR, FLR, uvf=lambda u, v: (u * 1.75, v * 2.4))
    # outside: skids, cross tubes and the boarding step
    for s in (1, -1):
        with at((0, 0, C), (0, 0, 0), (1, 1, s)):
            zz = -1.79 - C; tube([(-2.75, -2.40, zz), (-2.4, -2.40, zz), (2.4, -2.40, zz), (2.85, -2.33, zz), (3.25, -2.02, zz)], .055, PAINT, ODD, n=14, sub=5)
            for x in (-1.42, 1.33): tube([(x, -1.27, -.20), (x, -1.32, -.95), (x, -1.62, -1.62), (x, -2.36, zz)], .043, PAINT, ODD, n=14); box(.16, .13, .13, (x, -2.39, zz), PAINT, ODD, r=.03, seg=2)
            box(.72, .032, .17, (-.62, -1.70, -1.22 - C), PAINT, PND, r=.008, seg=2); [box(.66, .006, .010, (-.62, -1.682, z - C), CRACKLE, BLK, r=.002) for z in (-1.284, -1.252, -1.220, -1.188, -1.156)]; [tube([(x, -1.27, -.90 - C), (x, -1.42, -1.12 - C), (x, -1.70, -1.22 - C)], .014, PAINT, ODD, n=8) for x in (-.90, -.34)]
    # the belly skin just under the sill, and the skin over the roof that keeps the sky out
    for s in (1, -1): grid((lambda u, v, s=s: (1.36 - 2.80 * u if s > 0 else -1.44 + 2.80 * u, FL + .01 - .10 * math.sin(v * pi / 2) - .03 * v, C + s * (-1.31 + .30 * (1 - math.cos(v * pi / 2))) )), 12, 5, PAINT, OD, uvf=lambda u, v: (u * 2.8, v * .4)) if s > 0 else None
    box(2.78, .02, 2.60, (-.03, CL + .045, C), PAINT, OD, r=0); box(.02, 2.02, 2.60, (AFT - .03, -.23, C), PAINT, OD, r=0); box(2.80, .03, 2.56, (-.02, FL - .03, C), PAINT, OD, r=0)
# where each moving piece hangs from
PIVOT = dict(swing_belt=(1.246, .240, NEAR + .055), swing_tags=(1.170, .690, NEAR + .085), swing_radio=(AFT + .050, .045, -.560), swing_strap0=(-.62, .690, NEAR + .085), swing_strap1=(.60, .690, NEAR + .085), swing_dog=tuple(Vector((2.50, -.008, C - .035)) + 1.45 * (Matrix.Rotation(.45, 3, 'Y') @ Vector((-.034, .048, 0)))))

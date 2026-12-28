# Modelling kit for the cabin. Parts are numpy meshes in the game's own axes (metres, y up, the gunner looks out along -z, nose toward +x).
# Each part carries a surface (a tile from tiles.py), a tint, and a group: cab (cabin), shell (cockpit walls, skids), or a name of its own if it moves.
import numpy as np, math, bpy, bmesh, json, os
from mathutils import Matrix, Vector, Euler
PAINT, QUILT, FLOOR, CANVAS, CRACKLE, METAL, WOOD, CARD, DECAL, GLOW, LAMP = range(11); SIZE = [.8, .54, 1.0, .25, .2, .5, .3, .4, 1, 1, 1]   # metres a tile covers
HERE = os.path.dirname(os.path.abspath(__file__)); DEC = json.load(open(HERE + '/decals.json')); PARTS = []; R = np.random.default_rng(68)
class S: group = 'cab'; M = Matrix()
class group:
    def __init__(s, g): s.g = g
    def __enter__(s): s.o = S.group; S.group = s.g
    def __exit__(s, *a): S.group = s.o
class at:
    """everything inside is moved: at((x, y, z), (rx, ry, rz))"""
    def __init__(s, p=(0, 0, 0), r=(0, 0, 0), k=1): s.m = Matrix.Translation(p) @ Euler(r, 'XYZ').to_matrix().to_4x4() @ (Matrix.Scale(k, 4) if np.isscalar(k) else Matrix.Diagonal((*k, 1)))
    def __enter__(s): s.o = S.M; S.M = S.M @ s.m
    def __exit__(s, *a): S.M = s.o
def add(V, F, sf, tint, uv=None, crease=38, solid=True):
    """uv: per corner (list matching F) or None for box projection in the part's own space"""
    V = np.asarray(V, float); m = np.array(S.M); W = V @ m[:3, :3].T + m[:3, 3]; flip = np.linalg.det(m[:3, :3]) < 0; k = SIZE[sf]
    if uv is None:
        off = R.random(2); uv = []
        for f in F:
            p = V[list(f)]; n = np.zeros(3)
            for i in range(len(f)): n += np.cross(p[i], p[(i + 1) % len(f)])
            a = int(np.abs(n).argmax()); q = p[:, [2, 1]] * [-np.sign(n[0]) or 1, 1] if a == 0 else p[:, [0, 2]] if a == 1 else p[:, [0, 1]] * [np.sign(n[2]) or 1, 1]; uv.append(q / k + (off if sf != QUILT else 0))
    if solid: flip = sum(float(np.dot(W[f[0]], np.cross(W[f[i]], W[f[i + 1]]))) for f in F for i in range(1, len(f) - 1)) < 0   # a closed part must hold a positive volume
    if flip: F = [tuple(reversed(f)) for f in F]; uv = [u[::-1] for u in uv]
    PARTS.append(dict(V=W, F=[tuple(f) for f in F], uv=[np.asarray(u, float) for u in uv], sf=sf, tint=tint, g=S.group, crease=crease))
def from_bm(bm, sf, tint, **o):
    bm.verts.ensure_lookup_table(); bm.verts.index_update(); V = [v.co[:] for v in bm.verts]; F = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); add(V, F, sf, tint, **o)
def box(w, h, d, p, sf, tint, r=.006, seg=1, rot=(0, 0, 0), **o):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(w, h, d), verts=bm.verts); r = min(r, min(w, h, d) * .45)
    if r > 0: bmesh.ops.bevel(bm, geom=list(bm.edges), offset=r, segments=seg, profile=.5, affect='EDGES', clamp_overlap=True)
    with at(p, rot): from_bm(bm, sf, tint, **o)
def prism(poly, d, p, sf, tint, r=.003, seg=1, rot=(0, 0, 0), **o):
    """a flat outline in x, y given a thickness d along z, centred"""
    bm = bmesh.new(); vs = [bm.verts.new((x, y, -d / 2)) for x, y in poly]; f = bm.faces.new(vs); e = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, 0, d), verts=[v for v in e['geom'] if isinstance(v, bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if r > 0: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.calc_face_angle(0) > .6], offset=r, segments=seg, profile=.5, affect='EDGES', clamp_overlap=True)
    with at(p, rot): from_bm(bm, sf, tint, **o)
def lathe(prof, n, p, sf, tint, rot=(0, 0, 0), foot=True, **o):
    """prof: (radius, y) from bottom to top, spun round y; ends close themselves"""
    V, F = [], []; k = len(prof); per = 2 * math.pi * max(q[0] for q in prof); s = SIZE[sf]
    for r, y in prof: V += [(r * math.cos(a), y, -r * math.sin(a)) for a in np.arange(n) / n * 2 * math.pi]
    L = np.r_[0, np.cumsum([math.dist(prof[i], prof[i + 1]) for i in range(k - 1)])]; uv = []; reps = max(1, round(per / s)) * s if per > s * .5 else per; o1, o2 = R.random(2)
    for i in range(k - 1):
        for j in range(n): F.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j)); a, b = j / n * reps / s + o1, (j + 1) / n * reps / s + o1; c, d = L[i] / s + o2, L[i + 1] / s + o2; uv.append([(a, c), (b, c), (b, d), (a, d)])
    for i, f in ((0, tuple(range(n))[::-1]), (k - 1, tuple(range(n)))):
        if prof[i][0] > 1e-4 and (i or foot): F.append(tuple(i * n + j for j in f)); uv.append([(V[i * n + j][0] / s, V[i * n + j][2] / s) for j in f])
    with at(p, rot): add(V, F, sf, tint, uv=uv, **o)
def cyl(r, h, p, sf, tint, n=12, r2=None, b=.002, rot=(0, 0, 0), **o): r2 = r if r2 is None else r2; b = min(b, r * .4, h * .3); lathe([(r - b, -h / 2), (r, -h / 2 + b), (r2, h / 2 - b), (r2 - b, h / 2)] if b > 0 else [(r, -h / 2), (r2, h / 2)], n, p, sf, tint, rot, **o)
def ball(r, p, sf, tint, n=14, m=8, k=(1, 1, 1), rot=(0, 0, 0), **o):
    with at(p, rot, k): lathe([(r * max(math.sin(t), 1e-5), -r * math.cos(t)) for t in np.linspace(0, math.pi, m + 1)], n, (0, 0, 0), sf, tint, crease=80, **o)
def spline(P, n):
    P = np.asarray(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(len(P) - 1):
        a, b, c, d = Q[i:i + 4]
        for t in np.arange(n) / n: o.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(o + [P[-1]])
def sweep(prof, path, sf, tint, closed=False, ring=True, up=None, uvk=1, **o):
    """carry a 2D outline along a path. up: fixed 'across' direction, else a frame that does not twist"""
    P = np.asarray(path, float); n = len(P); k = len(prof); T = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    if not closed: T[0], T[-1] = P[1] - P[0], P[-1] - P[-2]
    T /= np.linalg.norm(T, axis=1, keepdims=True); V, F, uv = [], [], []; a = np.array([0, 1, 0]) if abs(T[0][1]) < .9 else np.array([1, 0, 0]); u = np.cross(np.cross(T[0], a), T[0]); s = SIZE[sf]; o1, o2 = R.random(2)
    for i in range(n):
        if up is not None: u = np.asarray(up[i] if np.ndim(up) == 2 else up, float); v = np.cross(T[i], u); v /= np.linalg.norm(v)
        else: u = u - T[i] * (u @ T[i]); u /= np.linalg.norm(u); v = np.cross(T[i], u)
        m = 1.
        if up is not None and (closed or 0 < i < n - 1):   # keep the width through a corner
            t0 = P[i] - P[i - 1]; m = 1 / max(.5, (t0 / np.linalg.norm(t0)) @ T[i])
        V += [P[i] + v * x * m + u * y for x, y in prof]
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([P, P[:1]]), axis=0), axis=1))]; q = np.r_[0, np.cumsum([math.dist(prof[i], prof[(i + 1) % k]) for i in range(k)])]
    for i in range(n if closed else n - 1):
        for j in range(k if ring else k - 1): j2, i2 = (j + 1) % k, (i + 1) % n; F.append((i * k + j, i2 * k + j, i2 * k + j2, i * k + j2)); uv.append([(L[i] / s + o1, q[j] / s + o2), (L[i + 1] / s + o1, q[j] / s + o2), (L[i + 1] / s + o1, q[j + 1] / s + o2), (L[i] / s + o1, q[j + 1] / s + o2)])
    if ring and not closed: F += [tuple(range(k))[::-1][::1], tuple((n - 1) * k + j for j in range(k))]; uv += [[(x / s, y / s) for x, y in prof][::-1], [(x / s, y / s) for x, y in prof]]
    add(V, F, sf, tint, uv=uv, **o)
def tube(P, r, sf, tint, n=8, sub=6, **o): sweep([(r * math.cos(a), r * math.sin(a)) for a in np.arange(n) / n * 2 * math.pi], spline(P, sub) if sub > 1 else P, sf, tint, crease=60, **o)
def strap(P, w, t, sf, tint, up=None, sub=6, **o): sweep([(-w / 2, -t / 2), (w / 2, -t / 2), (w / 2, t / 2), (-w / 2, t / 2)], spline(P, sub) if sub > 1 else P, sf, tint, up=up, crease=50, **o)
def grid(fn, nu, nv, sf, tint, uvf=None, **o):
    """fn(u, v) -> point, u and v in 0..1; front is where u runs right and v runs up"""
    V = [fn(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]; F, uv = [], []; s = SIZE[sf]; uvf = uvf or (lambda u, v: (u, v))
    for j in range(nv):
        for i in range(nu): a = j * (nu + 1) + i; F.append((a, a + 1, a + nu + 2, a + nu + 1)); uv.append([np.array(uvf((i + x) / nu, (j + y) / nv)) / s for x, y in ((0, 0), (1, 0), (1, 1), (0, 1))])
    add(V, F, sf, tint, uv=uv, **{'crease': 80, 'solid': False, **o})
def decal(name, w, p=(0, 0, 0), rot=(0, 0, 0), tint=(1, 1, 1), sf=DECAL, h=None, fn=None, nu=1, nv=1):
    """a printed piece facing +z, w metres wide. fn bends it: fn(x, y) -> point"""
    a = DEC[name]; h = h or w / a[4]
    with at(p, rot): grid((lambda u, v: fn((u - .5) * w, (v - .5) * h)) if fn else (lambda u, v: ((u - .5) * w, (v - .5) * h, 0)), nu, nv, sf, tint, uvf=lambda u, v: (a[0] + (a[2] - a[0]) * u, a[1] + (a[3] - a[1]) * v))
def rivet(p, d, r=.0048, sf=PAINT, tint=None): 
    z = Vector((0, 1, 0)).rotation_difference(Vector(d)).to_euler(); lathe([(r, 0), (r * .62, r * .55)], 6, p, sf, tint, rot=tuple(z), crease=80, foot=False)
def bolt(p, d, r=.008, sf=METAL, tint=(.30, .30, .29)): lathe([(r * 1.4, 0), (r * 1.3, r * .2), (r, r * .22), (r * .9, r * .9)], 6, p, sf, tint, rot=tuple(Vector((0, 1, 0)).rotation_difference(Vector(d)).to_euler()), crease=30, foot=False)
def quilt(w, h, p, rot, tint, bulge=.010, snaps=True, cell=.09):
    """a sound blanket facing +z: puffed cloth, bound edge, press studs"""
    nu, nv = max(2, round(w / .05)), max(2, round(h / .05)); sd = R.random(4) * 6.28
    f = lambda u, v: ((u - .5) * w, (v - .5) * h, .016 * min(1, min(u, 1 - u) * w / .02, min(v, 1 - v) * h / .02) ** .5 + bulge * (.5 + .5 * math.sin(u * w * 7 + sd[0]) * math.sin(v * h * 6 + sd[1])) * min(1, min(u, 1 - u) * w / .10, min(v, 1 - v) * h / .10))
    kx, ky = round(w / cell) * cell / w if w > .15 else 1, round(h / cell) * cell / h if h > .15 else 1
    with at(p, rot):
        grid(f, nu, nv, QUILT, tint, uvf=lambda u, v: (u * w * kx, v * h * ky)); t = tuple(c * .72 for c in tint); b = .022
        for s in (-1, 1): box(w, b, .017, (0, s * (h / 2 - b / 2), .009), CANVAS, t, r=.005); box(b, h - 2 * b, .017, (s * (w / 2 - b / 2), 0, .009), CANVAS, t, r=.005)
        if snaps:
            for s in (-1, 1):
                for x in np.linspace(-w / 2 + .05, w / 2 - .05, max(2, round(w / .22))): lathe([(.0088, 0), (.0066, .0036)], 8, (x, s * (h / 2 - b / 2), .017), METAL, (.20, .20, .17), rot=(math.pi / 2, 0, 0), foot=False)
                for y in np.linspace(-h / 2, h / 2, max(2, round(h / .22)) + 2)[1:-1]: lathe([(.0088, 0), (.0066, .0036)], 8, (s * (w / 2 - b / 2), y, .017), METAL, (.20, .20, .17), rot=(math.pi / 2, 0, 0), foot=False)
def normals(P):
    """corner normals: big faces lead, and edges sharper than the crease stay sharp"""
    V, F = P['V'], P['F']; N = np.array([sum(np.cross(V[f[i]] - V[f[0]], V[f[i + 1]] - V[f[0]]) for i in range(1, len(f) - 1)) for f in F]); A = np.linalg.norm(N, axis=1, keepdims=True); U = N / np.maximum(A, 1e-14); c = math.cos(math.radians(P['crease'])); inc = [[] for _ in V]
    for i, f in enumerate(F):
        for v in f: inc[v].append(i)
    out = []
    for i, f in enumerate(F):
        r = []
        for v in f: q = inc[v]; n = sum((N[j] for j in q if U[j] @ U[i] > c), np.zeros(3)); l = np.linalg.norm(n); r.append(n / l if l > 1e-14 else U[i])
        out.append(r)
    return out

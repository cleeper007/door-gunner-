"""Grows the leaf cards of the foliage atlas and renders them with Cycles.

  python3 grow.py <out dir> [size] [samples] [names...]

Every card is real geometry under an even white sky, so the picture holds leaf colour times the shade inside the spray.
Writes <name>_c.png (colour and coverage) and <name>_n.png (normals). pack.py puts them into tex/fol_*.webp.
"""
import bpy, sys, numpy as np
out = sys.argv[1]; SIZE = int(sys.argv[2]) if len(sys.argv) > 2 else 1024; SPP = int(sys.argv[3]) if len(sys.argv) > 3 else 48; only = sys.argv[4:]
n3 = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)
A = lambda *a: np.array(a, float)

class Mesh:
    def __init__(s): s.P = []; s.F = []; s.C = []; s.n = 0
    def add(s, P, F, C): s.P.append(P); s.F.append(F + s.n); s.C.append(C); s.n += len(P)
    def leaf(s, O, d, up, L, W, col, curl=.3, fold=.25, tip=.55, seg=5, edge=None, twist=0.):
        """blade from O along d, face towards up; widest at tip, folded on the midrib, curling down"""
        d = n3(d); side = n3(np.cross(d, up)); nn = np.cross(side, d); t = np.linspace(0, 1, seg + 1); pk = np.log(.5) / np.log(tip); w = W * .5 * np.sin(np.pi * np.clip(t, .015, .985) ** pk) ** (.85 if W < L * .8 else .55); w[-1] = W * .015
        a = twist * t; sd = side * np.cos(a)[:, None] + nn * np.sin(a)[:, None]; up2 = nn * np.cos(a)[:, None] - side * np.sin(a)[:, None]
        m = O + d * (t * L)[:, None] - nn * (curl * t ** 2 * L)[:, None]; P = np.concatenate([m - sd * w[:, None] + up2 * (w * fold)[:, None], m, m + sd * w[:, None] + up2 * (w * fold)[:, None]]); k = seg + 1
        F = [[i, i + 1, k + i + 1, k + i] for i in range(seg)] + [[k + i, k + i + 1, 2 * k + i + 1, 2 * k + i] for i in range(seg)]; c = np.array(col); g = (.88 + .2 * t)[:, None]
        e = c if edge is None else np.array(edge); s.add(P, np.array(F), np.concatenate([e * g, np.minimum(c * 1.35 + [.012, .014, .004], 1) * g, e * g]))
    def rod(s, pts, r0, r1, col, sides=5):
        pts = np.array(pts, float); k = len(pts); T = n3(np.gradient(pts, axis=0)); u = n3(np.cross(T, A(.13, .2, 1))); v = np.cross(T, u); r = np.linspace(r0, r1, k); a = np.arange(sides) / sides * 2 * np.pi
        P = np.concatenate([pts + (u * np.cos(q) + v * np.sin(q)) * r[:, None] for q in a]); F = [[i * k + j, i * k + j + 1, (i + 1) % sides * k + j + 1, (i + 1) % sides * k + j] for i in range(sides) for j in range(k - 1)]; s.add(P, np.array(F), np.tile(np.array(col, float), (len(P), 1)))

def curve(a, d, L, bend, n=7):
    """a twig that starts along d and is pulled towards bend"""
    p = [np.array(a, float)]; d = n3(np.array(d, float))
    for _ in range(n - 1): d = n3(d + np.array(bend, float) / n); p.append(p[-1] + d * L / (n - 1))
    return np.array(p)
def along(p, t): q = t * (len(p) - 1); i = min(int(q), len(p) - 2); return p[i] + (p[i + 1] - p[i]) * (q - i), n3(p[i + 1] - p[i])

# leaf length and width, leaves per twig, twig length; colours are linear reflectance
KIND = dict(
    A=dict(sh=17, L=.062, W=.029, n=9, tw=.17, tip=.55, droop=.5, col=(.050, .078, .024), young=(.125, .165, .040), yp=.14, var=.25),          # figs: broad, leathery, dark olive
    B=dict(sh=22, L=.046, W=.023, n=11, tw=.15, tip=.5, droop=.3, col=(.070, .098, .026), young=(.170, .200, .045), yp=.22, var=.3),            # small leaved, yellower
    C=dict(sh=21, L=.088, W=.021, n=9, tw=.13, tip=.42, droop=1.0, col=(.036, .064, .030), young=(.150, .088, .042), yp=.12, var=.25, whorl=1), # mango habit: hanging tufts, bronze flush
    D=dict(sh=11, L=.100, W=.052, n=7, tw=.17, tip=.5, droop=.35, col=(.078, .108, .034), young=(.150, .175, .050), yp=.15, var=.25, pin=11))   # feathery, compound leaves
BARKC = (.12, .098, .072)
def spray(kind, seed):
    K = KIND[kind]; R = np.random.default_rng(seed); u = R.uniform; m = Mesh(); ed = u(0, 6.28, 3); lim = lambda a: .47 + .035 * np.sin(a * 3 + ed[0]) + .03 * np.sin(a * 5 + ed[1]) + .02 * np.sin(a * 9 + ed[2]) - .03
    inn = lambda p, g=.02: .5 * g < p[0] < 1 - .5 * g and p[1] < 1 - g and np.hypot(p[0] - .5, (p[1] - .50) * .94) < lim(np.arctan2(p[1] - .50, p[0] - .5)) * (1.06 if p[1] > .3 else 1.15)
    def leafy(O, d, tone, young):
        c = np.array(K['young'] if young else K['col']) * tone * (1 + u(-K['var'], K['var'], 3) * .5) * u(.82, 1.2); L = K['L'] * u(.65, 1.08) * (.8 if young else 1)
        d = n3(np.array(d) + A(0, -.38 * K['droop'] * u(.4, 1.5), .10)); up = n3(A(u(-.5, .5), u(.0, .9), u(.45, 1.2)))
        if R.random() < .012: c = A(.20, .135, .045) * u(.6, 1.1)  # the odd dying leaf
        if K.get('pin'):
            p = curve(O, d, L, (0, -.5, -.1), 6); m.rod(p, .0011, .0006, np.array(K['col']) * 1.2, 3); sd = n3(np.cross(d, up)); n = K['pin']
            for i in range(1, n + 1):
                t = i / (n + .2); P, D = along(p, t); l = K['W'] * .55 * np.sin(np.pi * (t * .78 + .14)) * u(.85, 1.1)
                for e in (-1, 1): m.leaf(P, sd * e + D * .45, up, l, l * .30, c * u(.88, 1.12), .15, .1, .55, 3)
        else: m.leaf(O, d, up, L, K['W'] * u(.85, 1.15), c, u(.05, .55), u(.1, .4), K['tip'], 5, edge=c * u(.9, 1.05), twist=u(-.5, .5))
    def shoot(O, d, L, tone):
        young = R.random() < K['yp']; p = curve(O, d, L, (u(-.4, .4), -.75 * K['droop'], u(-.1, .3)), 6)
        if not inn(p[-1], .03): return
        m.rod(p, .0021, .001, BARKC, 4); n = int(K['n'] * u(.8, 1.25)); sd = n3(np.cross(p[-1] - p[0], A(u(-.3, .3), .3, 1)))
        for i in range(n):
            t = .52 + .48 * (i + 1) / n if K.get('whorl') else .12 + .88 * (i + 1) / n; P, D = along(p, min(t, .999)); a = i * 2.4 + u(-.4, .4)
            q = sd * np.cos(a) + np.cross(D, sd) * np.sin(a) if K.get('whorl') else sd * (1 if i % 2 else -1) + A(0, 0, u(-.2, .6)); q = q * u(.7, 1.1) + D * (.35 if i < n - 1 else 3)
            if inn(P + n3(q) * K['L'] * .9, .012): leafy(P, q, tone, young and t > .45)
    # a few leaders fan out from the base, each hung with side shoots all the way round
    k = 8 + (seed % 2)
    for i in range(k):
        a = (i - (k - 1) / 2) / k * 2.0 + u(-.12, .12); L = (.96 - .30 * abs(a)) * u(.76, 1.0); z = (.32, -.10, .12)[i % 3]; p = curve((.5 + u(-.01, .01), 0, z * .2), (np.sin(a) * .9, np.cos(a), z + u(-.1, .1)), L, (np.sin(a) * .25 + u(-.2, .2), -.12 * abs(a), -z * .8), 9); m.rod(p, .0055, .0016, BARKC)
        ns = int((K.get('sh', 14)) * (.45 + .75 * L))
        for j in range(ns):
            t = .20 + .80 * (j + u(0, .6)) / ns; P, D = along(p, min(t, .999)); e = 1 if j % 2 else -1; sd = A(D[1], -D[0], 0) * e
            shoot(P, sd * u(.5, 1.) + D * u(.5, 1.1) + A(0, 0, u(-.45, .8)), K['tw'] * u(.7, 1.15) * (1.1 - .25 * t), u(.82, 1.18))
    return m
def frond(seed, dead=False):
    """coconut frond seen from above, 1 wide and 2 long: narrow hanging leaflets off a pale midrib"""
    R = np.random.default_rng(seed); u = R.uniform; m = Mesh(); X = .5; p = np.stack([X + .012 * np.sin(np.linspace(0, 2.4, 40) + seed), np.linspace(0, 1.93, 40), np.zeros(40)], 1); m.rod(p, .0145, .003, (.24, .21, .085) if not dead else (.23, .16, .09), 6); n = 84
    for i in range(n):
        t = .13 + .865 * (i / (n - 1)); P, D = along(p, min(t, .999)); l = .50 * np.sin(np.pi * np.clip(.20 + .80 * t, 0, 1) ** 1.05) ** .55 * (1 - .22 * t) * (1.0 if t < .93 else .8)
        for e in (-1, 1):
            if R.random() < .025: continue
            k = u(.88, 1.06); d = A(e * 1., .52 + .75 * t + u(-.12, .12), u(-.25, .12)); y = R.random(); c = np.array((.088, .112, .026)) * u(.75, 1.25) * (1 + A(u(-.12, .16), 0, u(-.2, .2)))
            if y < .10: c = A(.17, .15, .040) * u(.8, 1.1)
            if dead: c = A(.20, .135, .065) * u(.55, 1.2)
            q = n3(d); L = l * k; L = min(L, (.485 - .006) / max(abs(q[0]), .3)); m.leaf(P + A(0, 0, .006), q + A(0, 0, .10), A(-.35 * e, 0, 1), L, .0215 * u(.85, 1.15), c, u(.25, .5) if not dead else u(.1, 1.), .55, .36, 7, edge=c * .92, twist=u(-.5, .5) if not dead else u(-1.5, 1.5))
    return m
def nipa(seed):
    R = np.random.default_rng(seed); u = R.uniform; m = Mesh(); p = np.stack([np.full(40, .5), np.linspace(0, 1.9, 40), np.zeros(40)], 1); m.rod(p, .017, .004, (.17, .16, .06), 6); n = 46
    for i in range(n):
        t = .12 + .87 * i / (n - 1); P, D = along(p, min(t, .999)); l = .50 * np.sin(np.pi * (.18 + .74 * t)) ** .5
        for e in (-1, 1): l *= min(1, (1.985 - P[1]) / .62 + .12); d = n3(A(e, .75 + .7 * t + u(-.08, .08), u(-.1, .1))); c = np.array((.068, .100, .030)) * u(.75, 1.25) * (1 + A(u(-.1, .2), 0, 0)); m.leaf(P, d, A(-.2 * e, 0, 1), min(l * u(.9, 1.06), .478 / max(abs(d[0]), .3)), .030 * u(.9, 1.15), c, u(.08, .3), .4, .45, 6, edge=c * .93)
    return m
def hyacinth(seed):
    """floating rosettes: round glossy leaves on swollen stalks, seen from a low angle, with a few lilac flower heads"""
    R = np.random.default_rng(seed); u = R.uniform; m = Mesh()
    for i in range(11):
        o = A(.10 + .80 * (i + u(.1, .9)) / 11, u(.02, .10), u(-.2, .2)); big = u(.75, 1.15)
        for j in range(R.integers(7, 11)):
            a = u(0, 6.28); l = u(.10, .27) * big; d = n3(A(np.cos(a) * u(.3, .95), u(.55, 1.2), np.sin(a) * .8)); p = curve(o, d, l, (0, -.2, 0), 5); c = np.array((.085, .135, .030)) * u(.7, 1.3) * (1 + A(u(-.1, .25), 0, 0))
            if not (.05 < p[-1][0] < .95): continue
            m.rod(p, .008, .0045, c * 1.25, 5); D = n3(p[-1] - p[-2]); m.leaf(p[-1], D + A(np.cos(a) * .5, -.1, .15), A(-np.cos(a) * .5, .9, .75 + .3 * np.sin(a)), .125 * big * u(.8, 1.15), .112 * big * u(.85, 1.1), c, u(-.1, .4), u(.1, .45), .5, 12, edge=c * 1.03)
        if R.random() < .34:
            p = curve(o, (u(-.2, .2), 1, 0), .30 * big, (0, 0, 0), 4); m.rod(p, .006, .005, (.10, .15, .04), 5)
            for j in range(12): P, D = along(p, .62 + .37 * j / 12); a = j * 2.4; m.leaf(P, (np.cos(a), .5, np.sin(a)), (0, 1, .5), .036, .026, A(.42, .33, .62) * u(.8, 1.15), .2, .1, .6, 4)
    return m
JOBS = {'sprA-1': (spray, 'A', 11), 'sprA-2': (spray, 'A', 24), 'sprB-1': (spray, 'B', 31), 'sprB-2': (spray, 'B', 46), 'sprC-1': (spray, 'C', 53), 'sprC-2': (spray, 'C', 62), 'sprD-1': (spray, 'D', 71), 'sprD-2': (spray, 'D', 84),
    'frond': (frond, 3), 'frond-2': (frond, 9), 'frondd': (frond, 5, True), 'nipa': (nipa, 4), 'hya-1': (hyacinth, 2), 'hya-2': (hyacinth, 7)}

bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.render.threads_mode = 'FIXED'; S.render.threads = 4; S.cycles.use_denoising = False; S.cycles.max_bounces = 3; S.cycles.pixel_filter_type = 'BOX'; S.cycles.filter_width = 1.0
S.render.film_transparent = True; S.view_settings.view_transform = 'Raw'; S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGBA'; S.render.image_settings.color_depth = '16'
W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1)
def mat(normal):
    m = bpy.data.materials.new('m'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); L = t.links.new
    if normal:
        g = t.nodes.new('ShaderNodeNewGeometry'); e = t.nodes.new('ShaderNodeEmission'); a = t.nodes.new('ShaderNodeVectorMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = a.inputs[2].default_value = (.5, .5, .5); L(g.outputs['Normal'], a.inputs[0]); L(a.outputs[0], e.inputs[0]); L(e.outputs[0], o.inputs[0]); return m
    v = t.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'c'; d = t.nodes.new('ShaderNodeBsdfDiffuse'); r = t.nodes.new('ShaderNodeBsdfTranslucent'); x = t.nodes.new('ShaderNodeMixShader'); x.inputs[0].default_value = .22; L(v.outputs[0], d.inputs[0]); L(v.outputs[0], r.inputs[0]); L(d.outputs[0], x.inputs[1]); L(r.outputs[0], x.inputs[2]); L(x.outputs[0], o.inputs[0]); return m
MC, MN = mat(0), mat(1); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera = cam; cam.data.type = 'ORTHO'; cam.location = (0, 0, 5)
for name, (f, *a) in JOBS.items():
    if only and name not in only: continue
    m = f(*a); P = np.concatenate(m.P); Q = np.concatenate(m.F); C = np.concatenate(m.C); me = bpy.data.meshes.new(name); me.vertices.add(len(P)); me.vertices.foreach_set('co', P.ravel().astype(np.float32)); me.loops.add(Q.size); me.loops.foreach_set('vertex_index', Q.ravel().astype(np.int32)); me.polygons.add(len(Q)); me.polygons.foreach_set('loop_start', np.arange(0, Q.size, 4, dtype=np.int32)); me.update(); me.validate()
    at = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.concatenate([C, np.ones((len(C), 1))], 1).ravel().astype(np.float32)); me.shade_smooth() if hasattr(me, 'shade_smooth') else None
    ob = bpy.data.objects.new(name, me); S.collection.objects.link(ob); tall = name.startswith('frond') or name == 'nipa'; cam.location = (.5, 1. if tall else .5, 5); cam.data.ortho_scale = 2. if tall else 1.; S.render.resolution_x = SIZE; S.render.resolution_y = SIZE * (2 if tall else 1)
    for k, M, n in (('c', MC, SPP), ('n', MN, 12)): me.materials.clear(); me.materials.append(M); S.cycles.samples = n; S.render.filepath = f'{out}/{name}_{k}.png'; bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(ob); print('GROWN', name, len(P), flush=True)

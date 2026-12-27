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
    def __init__(s): s.P = []; s.F = []; s.C = []; s.G = []; s.n = 0; s.ball = None
    def add(s, P, F, C):  # ball: centre of the clump being built; its round normal is kept so a clump shades as one soft mass
        s.P.append(P); s.F.append(F + s.n); s.C.append(C); s.n += len(P); s.G.append(np.zeros((len(P), 3)) if s.ball is None else n3((P - s.ball[0]) * A(1, 1, 1) + A(0, .25, .55) * s.ball[1]))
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

# a card is one bough: a stem that forks to a dozen leafy clumps with sky between them. L, W: leaf size; n: leaves in a clump; r: clump radius
KIND = dict(
    A=dict(L=.050, W=.025, n=230, r=.125, k=19, tip=.55, hang=.35, col=(.052, .078, .023), young=(.110, .150, .036), yp=.10, var=.28),            # figs: broad, leathery, dark olive
    B=dict(L=.037, W=.018, n=330, r=.115, k=22, tip=.5, hang=.2, col=(.068, .094, .025), young=(.140, .172, .040), yp=.16, var=.3),              # small leaved, yellower
    C=dict(L=.074, W=.017, n=170, r=.128, k=18, tip=.42, hang=.95, col=(.046, .070, .024), young=(.112, .098, .038), yp=.07, var=.28),            # mango habit: hanging tufts, bronze flush
    D=dict(L=.088, W=.048, n=84, r=.130, k=17, tip=.5, hang=.3, col=(.072, .100, .030), young=(.128, .158, .042), yp=.10, var=.25, pin=10))      # feathery, compound leaves
BARKC = (.13, .115, .092)
def spray(kind, seed):
    K = KIND[kind]; R = np.random.default_rng(seed); u = R.uniform; m = Mesh(); ed = u(0, 6.28, 4)
    # the outline is ragged: lobes and bays, broad at the top and pulled in towards the stem
    edge = lambda a: .425 + .055 * np.sin(a * 2 + ed[0]) + .05 * np.sin(a * 3 + ed[1]) + .04 * np.sin(a * 5 + ed[2])
    def inside(p, g):
        x, y = p[0] - .5, p[1] - .50; q = np.hypot(x, y); return q + g * .55 < edge(np.arctan2(y, x)) * (1 if y > -.1 else 1.0) and g * .9 < p[0] < 1 - g * .9 and g * .75 < p[1] < 1 - g * .95
    C, t = [], 0
    while len(C) < K['k'] and t < 6000:
        t += 1; r = K['r'] * u(.62, 1.22); p = A(u(.04, .96), u(.05, .95), 0)
        if not inside(p, r) or any(np.hypot(*(p - c)[:2]) < (r + q) * .60 for c, q in C): continue
        p[2] = .16 * (1 - p[1]) + u(-.10, .10); C.append((p, r))  # low clumps stand in front, as on a dome
    keep = lambda p, g=.008: g < p[0] < 1 - g and p[1] < 1 - g
    def leafy(O, d, up, tone, young, size=1.):
        c = np.array(K['young'] if young else K['col']) * tone * (1 + u(-K['var'], K['var'], 3) * .4) * u(.80, 1.2); L = K['L'] * u(.62, 1.1) * (.8 if young else 1) * size; d = n3(d)
        if R.random() < .006: c = A(.17, .125, .050) * u(.6, 1.1)  # the odd dying leaf
        if not keep(O + d * L): return
        if K.get('pin'):
            p = curve(O, d, L, (0, -.6, -.1), 6); m.rod(p, .0010, .0006, np.array(K['col']) * 1.2, 3); sd = n3(np.cross(d, up)); n = K['pin']
            for i in range(1, n + 1):
                q = i / (n + .2); P, D = along(p, q); l = K['W'] * .55 * np.sin(np.pi * (q * .78 + .14)) * u(.85, 1.1)
                for e in (-1, 1): m.leaf(P, sd * e + D * .45, up, l, l * .32, c * u(.88, 1.12), .15, .1, .55, 3)
        else: m.leaf(O, d, up, L, K['W'] * u(.85, 1.15) * size, c, u(.05, .5), u(.1, .4), K['tip'], 4, edge=c * u(.9, 1.05), twist=u(-.5, .5))
    base = A(.5, -.02, 0); fork = [A(.5 + u(-.03, .03), u(.08, .16), -.04), A(.5 + u(-.05, .05), u(.30, .40), -.04)]; m.rod(curve(base, (0, 1, -.08), .42, (u(-.2, .2), 0, 0)),   .0052, .004, BARKC)
    for c, r in sorted(C, key=lambda q: q[0][2]):
        f = fork[0 if c[1] < .45 else 1] if u() < .8 else fork[0]; d = c - f; mid = f + d * .55 + A(0, -.05 * abs(d[0]) * 2 + u(-.02, .02), u(-.02, .02)); T = np.linspace(0, 1, 9)[:, None]; m.ball = None
        m.rod((1 - T) ** 2 * f + 2 * T * (1 - T) * mid + T ** 2 * (c + A(0, -.25 * r, 0)), .0032, .0014, BARKC, 4); tone = u(.86, 1.12); m.ball = (c, r); n = int(K['n'] * (r / K['r']) ** 1.7 * u(.85, 1.15)); young = R.random() < K['yp'] * 2.2; sq = u(.70, .92)
        for i in range(n):
            # leaves sit on the top and face of the clump and point out of it; some stray past the rim so no edge is round
            yy = 1 - (i + .5) / n * 1.62; a = i * 2.39996 + seed; q = np.sqrt(max(0, 1 - yy * yy)); o = A(np.cos(a) * q, yy, np.sin(a) * q)
            if o[2] < -.55: continue
            fr = u(.12, 1.0) ** .5 * (1.26 if R.random() < .14 else 1); P = c + o * r * fr * A(1.08, sq, 1); h = K['hang']
            if K.get('pin') or kind != 'C': d = o * A(1, .75, 1) + A(0, .15 - .55 * h * u(.3, 1.4), .12) + u(-.45, .45, 3)
            else: d = o * A(.75, .35, .8) + A(0, -.75 * h * u(.5, 1.4), .1) + u(-.35, .35, 3)
            leafy(P, d, n3(o * A(.7, .5, .7) + A(0, .55, .75) + u(-.35, .35, 3)), tone * u(.9, 1.1), young and o[1] > .1 or R.random() < K['yp'] * .4)
            if R.random() < .05: m.rod([c, P], .0012, .0007, BARKC, 3)
    # bare twig ends, a few poking out past the leaves
    m.ball = None
    for _ in range(5):
        c, r = C[R.integers(len(C))]; d = n3(c - A(.5, .3, 0) + u(-.1, .1, 3)); e = c + d * r * u(1.1, 1.5)
        if keep(e, .02): m.rod(curve(c, d, r * 1.4, u(-.5, .5, 3)), .0016, .0007, BARKC, 3)
    return m
def frond(seed, dead=False):
    """coconut frond seen from above, 1 wide and 2 long. The leaflets are narrow and stand a little apart, lean together in
    loose bunches with sky between the bunches, and shorten towards both ends; the game hangs them down either side of the rib"""
    R = np.random.default_rng(seed); u = R.uniform; m = Mesh(); X = .5; p = np.stack([X + .008 * np.sin(np.linspace(0, 2.4, 40) + seed), np.linspace(0, 1.90, 40), np.zeros(40)], 1)
    m.rod(p, .0150, .0030, (.30, .27, .10) if not dead else (.23, .16, .09), 6); n = 92
    for e in (-1, 1):
        left = 0; miss = 0
        for i in range(n):
            if left <= 0: left = R.integers(4, 13); c0 = i + left / 2.; size = u(.90, 1.06); hue = u(.84, 1.16); miss = 1 if (not dead and .12 < i / n < .9 and R.random() < .13) else 0
            left -= 1; t = .10 + .895 * (i / (n - 1)); P, D = along(p, min(t, .999))
            if miss and R.random() < .55 or R.random() < .02: continue
            l = .485 * np.interp(t, [.10, .16, .30, .55, .80, .93, 1.], [.42, .74, .98, 1., .80, .56, .34]) * size * u(.95, 1.03)
            pull = np.clip((c0 - i) * .030, -.13, .13)  # tips of a bunch lean towards its middle
            d = A(e, .50 + .30 * t + 1.6 * max(t - .72, 0) ** 1.15 * 2.2 + pull + u(-.035, .035), u(-.22, .10)); y = R.random(); c = np.array((.082, .122, .026)) * hue * u(.86, 1.15) * (1 + A(u(-.10, .16), 0, u(-.2, .2)))
            if y < .05: c = A(.19, .165, .045) * u(.8, 1.1)
            if dead: c = A(.155, .118, .072) * u(.55, 1.2)
            q = n3(d); L = min(l, (.485 - .006) / max(abs(q[0]), .3)); w = (.0155 if not dead else .010) * u(.85, 1.15) * (.65 + .35 * min(1, L / .4))
            m.leaf(P + A(0, 0, .006), q + A(0, 0, .10), A(-.35 * e, 0, 1), L, w, c, u(.10, .28) if not dead else u(.1, 1.), .55, .24, 7, edge=c * .92, twist=u(-.7, .7) if not dead else u(-1.5, 1.5))
    return m
def banana(seed):
    """a banana leaf laid flat, 1 wide and 2 long: a heavy pale rib, close fine veins and edges the wind has torn into strips"""
    R = np.random.default_rng(seed); u = R.uniform; m = Mesh(); Y = np.linspace(0, 1.90, 60); p = np.stack([np.full(60, .5), Y, np.full(60, .02)], 1); m.rod(p, .024, .005, (.33, .35, .13), 8); S_ = .955
    half = lambda t: .47 * np.interp(t, [0, .03, .10, .28, .60, .82, .94, 1.], [.10, .42, .74, .96, 1., .86, .52, .04])
    for e in (-1, 1):
        y = .02; k = 0
        while y < .985:
            w = u(.018, .05) if R.random() < .62 else u(.06, .17); y1 = min(y + w, .992); torn = R.random() < .8; g = u(.0, .010) if torn else 0; drop = u(-.05, .03); rag = u(.86, 1.0) if torn else 1.; m_ = max(4, int((y1 - y) * 330)); ph = u(0, 6); tone = u(.92, 1.10); dry = R.random() < .10
            for j in range(m_):  # one strip between two tears, drawn as its veins
                a, b = [y + (y1 - y) * (j + q) / m_ for q in (0, 1)]; pts = []; seg = 8
                for q in range(seg + 1):
                    s_ = q / seg; ends = []
                    for v, side in ((a, 0), (b, 1)):
                        W = half(v) * rag * (1 - (.10 if torn else .02) * abs(2 * (j + side) / m_ - 1) ** 5) * (1 + .012 * np.sin(v * 160 + ph)); edge_gap = g * s_ ** 1.5 * (1 if (side == 0 and j == 0) else -1 if (side == 1 and j == m_ - 1) else 0); ends.append((.5 + e * (.012 + (W - .012) * s_), 2 * S_ * (v + .045 * s_ ** 1.2) + 2 * edge_gap + drop * s_ ** 2 * .35, -.10 * s_ ** 2 + .004 * (1 if j % 2 else -1) * min(s_ * 4, 1) + drop * s_))
                    pts.append(ends)
                P = np.array([x[0] for x in pts] + [x[1] for x in pts]); P[:, 1] = np.minimum(P[:, 1], 1.985); K = seg + 1; F = np.array([[i, i + 1, K + i + 1, K + i] for i in range(seg)]); c = np.array((.092, .150, .030)) * tone * (1.03 if j % 2 else .97) * u(.96, 1.04); T = np.concatenate([np.linspace(0, 1, K)] * 2)[:, None]
                rim = A(.17, .125, .055) if dry else c * A(1.18, 1.06, .9); C = c * (1.16 - .18 * T) * (1 - np.clip((T - .90) * 10, 0, 1)) + rim * np.clip((T - .90) * 10, 0, 1); m.add(P, F, C)
            y = y1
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
    'frond': (frond, 3), 'frondd': (frond, 5, True), 'banana': (banana, 6), 'nipa': (nipa, 4), 'hya-1': (hyacinth, 2), 'hya-2': (hyacinth, 7)}

bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.render.threads_mode = 'FIXED'; S.render.threads = 4; S.cycles.use_denoising = False; S.cycles.max_bounces = 3; S.cycles.pixel_filter_type = 'BOX'; S.cycles.filter_width = 1.0
S.render.film_transparent = True; S.view_settings.view_transform = 'Raw'; S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGBA'; S.render.image_settings.color_depth = '16'
W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; t = W.node_tree; k_ = t.nodes['Background']; k_.inputs[0].default_value = (1, 1, 1, 1)
# boughs are lit from above and in front, so every clump gets a bright top and a dark underside; the other cards keep an even sky
tc = t.nodes.new('ShaderNodeTexCoord'); dt = t.nodes.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; ma = t.nodes.new('ShaderNodeMath'); ma.operation = 'MULTIPLY_ADD'; ma.use_clamp = False; mx = t.nodes.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; mx.inputs[1].default_value = .12
t.links.new(tc.outputs['Generated'], dt.inputs[0]); t.links.new(dt.outputs['Value'], ma.inputs[0]); t.links.new(ma.outputs[0], mx.inputs[0]); t.links.new(mx.outputs[0], k_.inputs[1])
def sky(up): dt.inputs[1].default_value = (0, .80, .60); ma.inputs[1].default_value = 1.35 if up else 0.; ma.inputs[2].default_value = .55 if up else 1.
def mat(normal):
    m = bpy.data.materials.new('m'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); L = t.links.new
    if normal:
        g = t.nodes.new('ShaderNodeNewGeometry'); e = t.nodes.new('ShaderNodeEmission'); a = t.nodes.new('ShaderNodeVectorMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = a.inputs[2].default_value = (.5, .5, .5); b = t.nodes.new('ShaderNodeAttribute'); b.attribute_name = 'g'; q = t.nodes.new('ShaderNodeVectorMath'); q.operation = 'SCALE'; q.inputs['Scale'].default_value = 1.5; e2 = t.nodes.new('ShaderNodeVectorMath'); z = t.nodes.new('ShaderNodeVectorMath'); z.operation = 'NORMALIZE'; L(b.outputs['Vector'], q.inputs[0]); L(g.outputs['Normal'], e2.inputs[0]); L(q.outputs[0], e2.inputs[1]); L(e2.outputs[0], z.inputs[0]); L(z.outputs[0], a.inputs[0]); L(a.outputs[0], e.inputs[0]); L(e.outputs[0], o.inputs[0]); return m
    v = t.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'c'; d = t.nodes.new('ShaderNodeBsdfDiffuse'); r = t.nodes.new('ShaderNodeBsdfTranslucent'); x = t.nodes.new('ShaderNodeMixShader'); x.inputs[0].default_value = .22; L(v.outputs[0], d.inputs[0]); L(v.outputs[0], r.inputs[0]); L(d.outputs[0], x.inputs[1]); L(r.outputs[0], x.inputs[2]); L(x.outputs[0], o.inputs[0]); return m
MC, MN = mat(0), mat(1); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera = cam; cam.data.type = 'ORTHO'; cam.location = (0, 0, 5)
for name, (f, *a) in JOBS.items():
    if only and name not in only: continue
    m = f(*a); P = np.concatenate(m.P); Q = np.concatenate(m.F); C = np.concatenate(m.C); me = bpy.data.meshes.new(name); me.vertices.add(len(P)); me.vertices.foreach_set('co', P.ravel().astype(np.float32)); me.loops.add(Q.size); me.loops.foreach_set('vertex_index', Q.ravel().astype(np.int32)); me.polygons.add(len(Q)); me.polygons.foreach_set('loop_start', np.arange(0, Q.size, 4, dtype=np.int32)); me.update(); me.validate()
    at = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.concatenate([C, np.ones((len(C), 1))], 1).ravel().astype(np.float32)); me.shade_smooth() if hasattr(me, 'shade_smooth') else None
    gn = me.attributes.new('g', 'FLOAT_VECTOR', 'POINT'); gn.data.foreach_set('vector', np.concatenate(m.G).ravel().astype(np.float32)); sky(name.startswith('spr'))
    ob = bpy.data.objects.new(name, me); S.collection.objects.link(ob); tall = name.startswith('frond') or name in ('nipa', 'banana'); cam.location = (.5, 1. if tall else .5, 5); cam.data.ortho_scale = 2. if tall else 1.; S.render.resolution_x = SIZE; S.render.resolution_y = SIZE * (2 if tall else 1)
    for k, M, n in (('c', MC, SPP), ('n', MN, 12)): me.materials.clear(); me.materials.append(M); S.cycles.samples = n; S.render.filepath = f'{out}/{name}_{k}.png'; bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(ob); print('GROWN', name, len(P), flush=True)

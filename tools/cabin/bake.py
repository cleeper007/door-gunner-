# Builds the cabin, bakes its light and packs it for the game: models/cabin.bin, tex/cb_light.webp, tex/cb_edge.webp
#   python3 bake.py [size 2048] [samples 96]        about eight minutes on four cores
# The light is baked as shares, not as a picture, so that every mood can use it:
#   cb_light  red: sky seen through the near door side, green: sky on the far side, blue: the ground outside. White means all of it.
#   cb_edge   red: edges where paint wears off, green and blue: sun that has come in by the near or the far door and bounced. Half size
import sys, struct, time; from scene import *
SIZE_, SPP = int(sys.argv[1]) if len(sys.argv) > 1 else 2048, int(sys.argv[2]) if len(sys.argv) > 2 else 96
sc = fresh(SPP); import build; from build import PIVOT; OUT = HERE + '/../../'; t0 = time.time(); say = lambda *a: print('%5.0fs' % (time.time() - t0), *a, flush=True)
# one mesh for the bake; tiny parts (rivets, studs) are lit from a single patch each instead of being unwrapped.
# So are wires, rings and handles: their faces are narrower than a texel, so most would get no light of their own and read as buried
def width(P):
    """how wide its faces are: nine tenths of the surface is on faces no wider than this"""
    V = P['V']; T = np.array([(f[0], f[j], f[j + 1]) for f in P['F'] for j in range(1, len(f) - 1)]); a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    A = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2; L = np.max([np.linalg.norm(b - a, axis=1), np.linalg.norm(c - b, axis=1), np.linalg.norm(a - c, axis=1)], axis=0); w = 2 * A / np.maximum(L, 1e-9); o = np.argsort(w); return float(w[o][min(len(o) - 1, np.searchsorted(np.cumsum(A[o]), .9 * A.sum()))])
wire = [float((P['V'].max(0) - P['V'].min(0)).max()) >= .030 and width(P) < .0055 for P in PARTS]
small = [float((P['V'].max(0) - P['V'].min(0)).max()) < .030 or wire[i] for i, P in enumerate(PARTS)]
def soup(keep):
    V, F, tint, who, corner, nr, n = [], [], [], [], [], [], 0
    for i, P in enumerate(PARTS):
        if not keep(i): continue
        g = float(np.dot(P['tint'], (.3, .55, .15))) * .8; g = .30 if P['sf'] == METAL else .35 if P['sf'] in (DECAL, GLOW) else g; NR = normals(P)
        for k, f in enumerate(P['F']):
            for j in range(1, len(f) - 1): F.append([n + f[0], n + f[j], n + f[j + 1]]); who.append(i); corner.append((k, 0, j, j + 1)); tint += [(g, g, g, 1)] * 3; nr += [NR[k][0], NR[k][j], NR[k][j + 1]]
        V.append(P['V']); n += len(P['V'])
    me = bpy.data.meshes.new('m'); me.from_pydata(np.vstack(V).tolist(), [], F); me.polygons.foreach_set('use_smooth', [True] * len(F)); a = me.color_attributes.new('tint', 'FLOAT_COLOR', 'CORNER'); a.data.foreach_set('color', np.array(tint, np.float32).ravel()); me.normals_split_custom_set(np.array(nr).tolist()); o = bpy.data.objects.new('m', me); sc.collection.objects.link(o); return o, who, corner
clear = [P['g'] == 'glass' for P in PARTS]      # glass takes no part in the bake
big, bw, bc = soup(lambda i: not small[i] and not clear[i]); tiny, tw, tc = soup(lambda i: small[i] and not clear[i]); say('big', len(bw), 'tiny', len(tw), 'triangles')
m = bpy.data.materials.new('g'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; t = N.new('ShaderNodeAttribute'); t.attribute_name = 'tint'; L.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0
im = bpy.data.images.new('b', SIZE_, SIZE_, float_buffer=True, alpha=True); im.colorspace_settings.name = 'Non-Color'; ti = N.new('ShaderNodeTexImage'); ti.image = im; N.active = ti
for o in (big, tiny): o.data.materials.append(m)
big.data.uv_layers.new(name='l'); bpy.context.view_layer.objects.active = big; big.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=1.1 / SIZE_, margin_method='ADD', area_weight=0, correct_aspect=False, scale_to_bounds=False)
bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=1.3 / SIZE_, margin_method='ADD', rotate=True); bpy.ops.object.mode_set(mode='OBJECT'); UV = np.empty(len(bw) * 6, np.float32); big.data.uv_layers['l'].data.foreach_get('uv', UV); UV = UV.reshape(-1, 3, 2)
hold = 44 / SIZE_; UV[..., 1] = UV[..., 1] * (1 - hold) + hold; UV[..., 0] = np.clip(UV[..., 0], 0, 1); big.data.uv_layers['l'].data.foreach_set('uv', UV.ravel())      # the bottom strip is kept for the tiny parts
A_, B_ = UV[:, 1] - UV[:, 0], UV[:, 2] - UV[:, 0]; area = np.abs(A_[:, 0] * B_[:, 1] - A_[:, 1] * B_[:, 0]).sum() / 2; say('unwrapped, share of the sheet used', round(float(area), 3)); vc = tiny.data.color_attributes.new('out', 'FLOAT_COLOR', 'CORNER'); tiny.data.color_attributes.active_color = vc
def bake(kind, **o):
    sc.render.bake.margin = 0
    for ob, tgt in ((big, 'IMAGE_TEXTURES'), (tiny, 'VERTEX_COLORS')):
        bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob; bpy.ops.object.bake(type=kind, target=tgt, use_clear=True, margin=0, **o)
    p = np.empty(SIZE_ * SIZE_ * 4, np.float32); im.pixels.foreach_get(p); q = np.empty(len(tw) * 12, np.float32); tiny.data.color_attributes['out'].data.foreach_get('color', q); say('baked', kind); return p.reshape(SIZE_, SIZE_, 4)[..., :3].copy(), q.reshape(-1, 3, 4)[..., :3]
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 5; sc.cycles.sample_clamp_indirect = 4; W = world()
# sky and ground: a world that is red over the near side, green over the far side and blue below
N, L = W.node_tree.nodes, W.node_tree.links; N.clear(); g = N.new('ShaderNodeTexCoord'); s = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Generated'], s.inputs[0]); mk = lambda op, a, bb: (lambda n: (setattr(n, 'operation', op), [L.new(v, n.inputs[i]) if hasattr(v, 'links') else setattr(n.inputs[i], 'default_value', v) for i, v in enumerate((a, bb))], n.outputs[0])[-1])(N.new('ShaderNodeMath'))
up = mk('GREATER_THAN', s.outputs[1], 0.); nr = mk('LESS_THAN', s.outputs[2], 0.); c = N.new('ShaderNodeCombineColor'); L.new(mk('MULTIPLY', up, nr), c.inputs[0]); L.new(mk('MULTIPLY', up, mk('SUBTRACT', 1., nr)), c.inputs[1]); L.new(mk('SUBTRACT', 1., up), c.inputs[2]); bg = N.new('ShaderNodeBackground'); L.new(c.outputs[0], bg.inputs[0]); wo = N.new('ShaderNodeOutputWorld'); L.new(bg.outputs[0], wo.inputs[0])
light, lt = bake('DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}); raw = light.sum(-1)
# sun by either door, only what bounces
bg.inputs[0].default_value = (0, 0, 0, 1); [L.remove(l) for l in list(L) if l.to_node == bg]; dirs = [(az, el) for az in (-55, -20, 20, 55) for el in (14, 34)]
for sgn, col in ((-1, (1, 0, 0)), (1, (0, 1, 0))):
    for az, el in dirs: l = bpy.data.lights.new('s', 'SUN'); l.energy = math.pi / len(dirs); l.angle = .1; l.color = col; o = bpy.data.objects.new('s', l); o.rotation_mode = 'QUATERNION'; a, e = math.radians(az), math.radians(el); o.rotation_quaternion = Vector((math.sin(a) * math.cos(e), math.sin(e), sgn * math.cos(a) * math.cos(e))).to_track_quat('Z', 'Y'); sc.collection.objects.link(o)
sun, st = bake('DIFFUSE', pass_filter={'INDIRECT'})
# edges: where a rounded-over normal parts from the real one, on the outside of a corner only
N, L = m.node_tree.nodes, m.node_tree.links; bv = N.new('ShaderNodeBevel'); bv.samples = 12; bv.inputs[0].default_value = .007; ge = N.new('ShaderNodeNewGeometry'); d = N.new('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; L.new(bv.outputs[0], d.inputs[0]); L.new(ge.outputs['Normal'], d.inputs[1]); ao = N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .02; ao.samples = 8
q = N.new('ShaderNodeMath'); q.operation = 'SUBTRACT'; q.inputs[0].default_value = 1; L.new(d.outputs['Value'], q.inputs[1]); q2 = N.new('ShaderNodeMath'); q2.operation = 'MULTIPLY'; L.new(q.outputs[0], q2.inputs[0]); L.new(ao.outputs['AO'], q2.inputs[1]); em = N.new('ShaderNodeEmission'); L.new(q2.outputs[0], em.inputs[0]); L.new(em.outputs[0], [n for n in N if n.type == 'OUTPUT_MATERIAL'][0].inputs[0]); sc.cycles.samples = 16
edge, et = bake('EMIT'); print('medians', [np.round(np.percentile(a[a.sum(-1) > 0], (5, 50, 95), axis=0), 3).tolist() for a in (light, sun, edge)])
# ---- clean up: smooth the grain without crossing from one island to another, then spread the colours past their edges ----
import cv2; from PIL import Image; from scipy.ndimage import distance_transform_edt as edt
P2 = np.round(UV * SIZE_ * 16 - 8).astype(np.int32)
# which texels each triangle really owns: the ones whose middle it covers, since only those were baked. Everything else is filled from the nearest of these
def texels(T):
    p = T * SIZE_ - .5; lo = np.maximum(np.ceil(p.min(0) - 1e-4), 0).astype(int); hi = np.minimum(np.floor(p.max(0) + 1e-4), SIZE_ - 1).astype(int)
    d = (p[1, 0] - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (p[1, 1] - p[0, 1])
    if (hi < lo).any() or abs(d) < 1e-9: return np.empty((0, 2), int)
    g = np.stack(np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1)), -1).reshape(-1, 2); q = g - p[0]
    u = (q[:, 0] * (p[2, 1] - p[0, 1]) - q[:, 1] * (p[2, 0] - p[0, 0])) / d; v = (q[:, 1] * (p[1, 0] - p[0, 0]) - q[:, 0] * (p[1, 1] - p[0, 1])) / d
    return g[(u > -1e-4) & (v > -1e-4) & (u + v < 1 + 1e-4)]
TX = [texels(t) for t in UV]; ok = np.zeros((SIZE_, SIZE_), bool)
for t in TX: ok[t[:, 1], t[:, 0]] = True
def clean(a, sig, gam):
    a = np.clip(a, 0, 1) ** (1 / gam); x = a.copy(); j = edt(~ok, return_distances=False, return_indices=True); x = x[j[0], j[1]].astype(np.float32); return np.where(ok[..., None], cv2.bilateralFilter(x, 7, sig, 2.2), x) if sig else x
# a face is hidden when the texels it owns saw no light at all. One too thin to own a texel is kept,
# unless every face it touches is hidden. Whatever swings or comes and goes is kept whole, since what is hidden at rest may not be later
from scipy.ndimage import maximum_filter; reach = maximum_filter(raw, 3); nb = len(bw)
has = np.array([len(t) > 0 for t in TX]); lit = np.array([len(t) > 0 and reach[t[:, 1], t[:, 0]].max() >= 4e-4 for t in TX])
loose = np.array([PARTS[i]['g'].startswith(('swing_', 'day_')) for i in bw]); corn = np.array([[PARTS[bw[t]]['F'][bc[t][0]][j] for j in bc[t][1:]] for t in range(nb)])
touch = {}
for t in range(nb):
    for v in corn[t]: touch.setdefault((bw[t], v), []).append(t)
dark = has & ~lit
for t in np.nonzero(~has)[0]:
    q = [u for v in corn[t] for u in touch[(bw[t], v)] if has[u]]; dark[t] = bool(q) and not lit[q].any()
dark &= ~loose
print('faces without a texel of their own', int((~has).sum()), ' hidden faces dropped', int(dark.sum()))
light = clean(light, .10, 2); edge = np.dstack([clean(edge * 2.2, 0, 1)[..., :1], clean(sun * 4, .10, 2)[..., :2]]); f = lambda a, g: np.clip(a, 0, 1) ** (1 / g); lt, et = f(lt, 2), np.dstack([f(et * 0, 1)[..., :1], f(st * 4, 2)[..., :2]])
# a sliver that is part of a bigger island has just been filled from its own neighbours. A whole island too thin for any texel has strangers next to it in the
# atlas, so it is painted with the light of the nearest lit face of its part that faces much the same way
root = list(range(nb))
def top(t):
    while root[t] != t: root[t] = root[root[t]]; t = root[t]
    return t
seen = {}
for t in range(nb):
    for c, v in enumerate(corn[t]):
        u = seen.setdefault((bw[t], v, *np.round(UV[t][c] * SIZE_ * 4).astype(int)), t); root[top(t)] = top(u)
grown = {top(t) for t in range(nb) if has[t]}; alone = [t for t in range(nb) if not dark[t] and top(t) not in grown]
tv = np.array([PARTS[bw[t]]['V'][corn[t]] for t in range(nb)]); mid = tv.mean(1); fn = np.cross(tv[:, 1] - tv[:, 0], tv[:, 2] - tv[:, 0]); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-14)
from scipy.spatial import cKDTree; donor = {}
for t in np.nonzero(lit)[0]: donor.setdefault(bw[t], []).append(t)
donor = {i: (np.array(q), cKDTree(mid[q])) for i, q in donor.items()}; every = np.nonzero(lit)[0]; donor[None] = (every, cKDTree(mid[every]))
m = np.zeros((SIZE_, SIZE_), np.uint8)
for t in alone:
    q, tree = donor.get(bw[t], donor[None]); d, k = tree.query(mid[t], min(8, len(q))); d, k = np.atleast_1d(d), np.atleast_1d(k); x = TX[q[k[np.argmin(d + .02 * (1 - fn[q[k]] @ fn[t]))]]]; x, y = x[np.argsort(raw[x[:, 1], x[:, 0]])][len(x) // 2]
    lo = np.maximum(P2[t].min(0) // 16 - 2, 0); hi = np.minimum(P2[t].max(0) // 16 + 3, SIZE_); box = np.s_[lo[1]:hi[1], lo[0]:hi[0]]
    m[box] = 0; cv2.fillConvexPoly(m, P2[t], 255, shift=4); w = (cv2.dilate(m[box], np.ones((3, 3), np.uint8)) > 0) & ~ok[box]; light[box][w] = light[y, x]; edge[box][w] = edge[y, x]
print('slivers in islands of their own', len(alone))
# the tiny parts: a 3 x 3 patch each, along the bottom. A long wire gets a row of them, so its light can change along it
tp = sorted(set(tw)); tw_ = np.array(tw); tuv = {}; X = Y = 0
for i in tp:
    w = tw_ == i; V = np.array([PARTS[i]['V'][[PARTS[i]['F'][tc[t][0]][j] for j in tc[t][1:]]] for t in np.nonzero(w)[0]]).reshape(-1, 3); a, b = lt[w].reshape(-1, 3), et[w].reshape(-1, 3); n, s = 1, np.zeros(len(V))
    if wire[i]:
        ax = np.linalg.svd(V - V.mean(0), full_matrices=False)[2][0]; s = (V - V.mean(0)) @ ax; L = float(np.ptp(s)); s = (s - s.min()) / max(L, 1e-6); n = int(np.clip(round(L / .06) + 1, 1, 12))
    bin_ = np.round(s * (n - 1)).astype(int); seen = (a.sum(-1) > .03) if wire[i] else np.ones(len(a), bool); seen = seen if seen.any() else ~seen
    k = [j for j in range(n) if (seen & (bin_ == j)).any()]; va = np.array([a[seen & (bin_ == j)].mean(0) for j in k]); vb = np.array([b[seen & (bin_ == j)].mean(0) for j in k]); col = (np.arange(4 * n) + .5 - 2) / 4
    if X + 4 * n > SIZE_: X, Y = 0, Y + 4
    assert Y < 40, 'no room left for the tiny parts'
    for c in range(3): light[Y:Y + 4, X:X + 4 * n, c] = np.interp(col, k, va[:, c]); edge[Y:Y + 4, X:X + 4 * n, c] = np.interp(col, k, vb[:, c])
    tuv[i] = np.stack([(X + 2 + s * 4 * (n - 1)) / SIZE_, np.full(len(s), (Y + 2) / SIZE_)], -1).reshape(-1, 3, 2); X += 4 * n
edge = cv2.resize(edge.astype(np.float32), (SIZE_ // 2, SIZE_ // 2), interpolation=cv2.INTER_AREA)     # wear and bounced sun are soft enough for half size
for n, a, ql in (('light', light, 86), ('edge', edge, 80)): Image.fromarray((np.clip(a[::-1], 0, 1) * 255 + .5).astype(np.uint8)).save(f'{OUT}tex/cb_{n}.webp', quality=ql, method=6)
# ---- pack ----
rows = {}; head = []; blob = b''
# the film's airframe is slimmer at the nose than ours: whatever would stick out through its skin goes in a group of its own, 'nose', that the film leaves out
import base64; from mathutils.bvhtree import BVHTree
hu = json.load(open(OUT + 'models/craft.json'))['huey']; de = lambda k, t: np.frombuffer(base64.b64decode(hu[k]), t); HP = de('p', np.uint16).reshape(-1, 3) / 65535 * hu['s'] + np.array(hu['lo']); HT = BVHTree.FromPolygons(HP.tolist(), de('i', np.uint32 if hu.get('w') else np.uint16).reshape(-1, 3).tolist())
pokes = {}
def poke(p):
    k = tuple(np.round(p, 3))
    if p[0] < 1.4: return False      # the cabin itself fits: only the cockpit has to be trimmed
    if k not in pokes: q = Vector((p[0] + .04, p[1] * .89 + .277, p[2] - .35)); pokes[k] = any(HT.ray_cast(q + Vector(d) * .012, d)[0] is None for d in ((0, 1, 0), (0, -1, 0)))
    return pokes[k]
whole = {i: any(poke(v) for v in P['V']) for i, P in enumerate(PARTS) if P['g'] == 'cab' and P['V'][:, 0].max() > 1.2 and float((P['V'].max(0) - P['V'].min(0)).max()) < 1.2 or i < 0}; whole.update({i: any(poke(v) for v in P['V']) for i, P in enumerate(PARTS) if P['sf'] == FLOOR and P['V'][:, 0].min() > 1.4})
def tri(i, k, c, l2):
    P = PARTS[i]; f = P['F'][k]; g = rows.setdefault('nose' if P['g'] == 'cab' and (whole[i] if i in whole else any(poke(P['V'][f[c[j]]]) for j in range(3))) else P['g'], ({}, [], [])); idx = []
    for j in range(3):
        key = (i, f[c[j]], *np.round(NRM[i][k][c[j]], 2), *np.round(P['uv'][k][c[j]], 4), *np.round(l2[j], 5)); q = g[0].get(key)
        if q is None: q = g[0][key] = len(g[1]); g[1].append((*P['V'][f[c[j]]], *NRM[i][k][c[j]], *P['uv'][k][c[j]], *l2[j], *P['tint'], P['sf']))
        idx.append(q)
    if len(set(idx)) == 3: g[2].append(idx)
NRM = {i: normals(P) for i, P in enumerate(PARTS)}
for i, P in enumerate(PARTS):       # a sliver with no direction of its own borrows its neighbours', since a zero would turn a pixel black
    m = P['V'].mean(0)
    for k, f in enumerate(P['F']):
        for j, v in enumerate(f):
            if np.linalg.norm(NRM[i][k][j]) < .5: q = P['V'][v] - m; NRM[i][k][j] = q / max(np.linalg.norm(q), 1e-9)
for t in range(len(bw)): k, *c = bc[t]; dark[t] or tri(bw[t], k, c, UV[t])
for i, P in enumerate(PARTS):
    if clear[i]: [tri(i, k, (0, j, j + 1), [(0, 0)] * 3) for k, f in enumerate(P['F']) for j in range(1, len(f) - 1)]
at_ = {i: 0 for i in tp}
for t in range(len(tw)): k, *c = tc[t]; i = tw[t]; tri(i, k, c, tuv[i][at_[i]]); at_[i] += 1
def pad(b): return b + b'\0' * (-len(b) % 4)
for g, (_, V, I) in rows.items():
    V, I = np.array(V, np.float64), np.array(I)
    while len(I):      # pieces of at most 65535 corners, so the index stays small
        seen = np.zeros(len(V), bool); n = 0; cut = len(I)
        if len(np.unique(I)) > 65535:
            for a in range(0, len(I), 256):
                seen[I[a:a + 256]] = True
                if seen.sum() > 64800: cut = a; break
        J, I = I[:cut], I[cut:]; u, inv = np.unique(J, return_inverse=True); v = V[u]; inv = inv.reshape(-1); lo = v[:, :3].min(0); s = float((v[:, :3] - lo).max()); tl = v[:, 6:8].min(0); ts = float((v[:, 6:8] - tl).max()); o0 = len(blob)
        blob += np.round((v[:, :3] - lo) / s * 65535).astype(np.uint16).tobytes(); blob = pad(blob); blob += np.c_[np.round(v[:, 3:6] * 127), v[:, 13]].astype(np.int8).tobytes(); blob += np.round((v[:, 6:8] - tl) / ts * 65535).astype(np.uint16).tobytes(); blob += np.round(np.clip(v[:, 8:10], 0, 1) * 65535).astype(np.uint16).tobytes(); blob += np.c_[np.round(np.sqrt(np.clip(v[:, 10:13], 0, 1)) * 255), np.zeros(len(v))].astype(np.uint8).tobytes(); blob += inv.astype(np.uint16).tobytes(); blob = pad(blob)
        head.append(dict(g=g, n=len(v), t=len(J), o=o0, lo=[round(float(x), 5) for x in lo], s=round(s, 6), tl=[round(float(x), 5) for x in tl], ts=round(ts, 6), at=PIVOT.get(g)))
h = json.dumps(head, separators=(',', ':')).encode(); h += b' ' * (-len(h) % 4); open(OUT + 'models/cabin.bin', 'wb').write(struct.pack('<I', len(h)) + h + blob); say('packed', [(x['g'], x['n'], x['t']) for x in head], len(blob) >> 10, 'kB'); [say(f, os.path.getsize(OUT + f) >> 10, 'kB') for f in ('tex/cb_light.webp', 'tex/cb_edge.webp')]

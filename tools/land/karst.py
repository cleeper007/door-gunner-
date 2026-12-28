"""python3 karst.py OUT.bin [--draft] [--only k5] [--look DIR]    carves the three limestone towers into models/karst.bin

Needs numpy, scipy, scikit-image and bpy (for thinning the mesh). A tower is one unit high and stands on y = 0; js/world.js scales it to 60 to 250 m.
Each is a block of rock carved in 3D: pillars that share a foot, broken by upright joints into blocks that stand in and out, with level beds that overhang, gutters down
the face and a green skirt of fallen rock. The surface is taken off the block and thinned twice: a full one, and a light one for phones and for the river's mirror.
The normals and shade are read from the block itself, not the thinned mesh. Fine detail comes from tex/gr_rock_*.webp (rock.py).

karst.bin: a length, a JSON list of parts, then for each part its corners and triangles as steps from one to the next, one byte where they fit (js/util.js unpacks it).
"""
import sys, json, struct, numpy as np
from scipy import ndimage as nd
from skimage import measure
DRAFT = '--draft' in sys.argv; VOX = .009 if DRAFT else .0065; FULL, LIGHT = 17000, 5200  # VOX finer than .0065 gains nothing once thinned, and thins less evenly
LO = np.array([-.56, -.085, -.56]); HI = np.array([.56, 1.06, .56])
def smooth(a, b, v): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# pillars: x, z, how wide, how high, how far it leans in x and z. The first is the tallest
TOWERS = {
    'k5': dict(seed=5, dip=(.05, -.03), foot=.40, pillars=[(.02, .0, .150, .985, .03, -.02), (-.13, .05, .125, .80, -.01, .01), (.13, -.10, .115, .70, .02, -.01), (.10, .13, .100, .56, .01, .01), (-.10, -.15, .105, .47, 0, 0), (-.23, .0, .070, .40, -.01, 0), (.24, .03, .070, .33, 0, 0)]),
    'k12': dict(seed=12, dip=(-.07, .04), foot=.44, pillars=[(-.08, .02, .135, .945, -.03, .0), (.07, .05, .125, .74, .02, .01), (.21, .03, .115, .60, .02, .0), (-.21, -.06, .095, .66, -.02, -.01), (.05, -.12, .105, .52, 0, -.01), (.32, .10, .080, .36, 0, 0), (-.10, .17, .085, .43, 0, .01)]),
    'k23': dict(seed=23, dip=(.03, .07), foot=.47, pillars=[(.20, -.14, .125, .915, .01, -.02), (.10, -.03, .130, .66, 0, .01), (.24, .06, .105, .55, .02, .0), (-.06, .06, .130, .50, -.01, .01), (-.22, .10, .125, .41, -.02, 0), (-.05, -.18, .095, .44, 0, -.01), (.07, .24, .095, .33, 0, 0), (-.33, -.06, .080, .27, 0, 0)]),
}

def block(name):
    """the rock as a field: more than 0 inside. Distances are in tower heights"""
    d = TOWERS[name]; r = np.random.default_rng(d['seed']); n = np.ceil((HI - LO) / VOX).astype(int); X, Y, Z = (np.float32(LO[i] + (np.arange(n[i]) + .5) * VOX) for i in range(3)); y, z, x = Y[:, None, None], Z[None, :, None], X[None, None, :]; sh = (n[1], n[2], n[0])
    def noise(sx, sy, oct=2, fall=.5): # lumps of about sx across and sy high, -1 to 1
        out = np.zeros(sh, np.float32); t = 0
        for o in range(oct):
            q = [max(4, int(round((HI[i] - LO[i]) / s * 2 ** o)) + 3) for i, s in ((1, sy), (2, sx), (0, sx))]; a = np.float32(r.uniform(-1, 1, q)); out += np.float32(nd.zoom(a, [sh[i] / q[i] for i in range(3)], order=2, mode='nearest', grid_mode=False))[:sh[0], :sh[1], :sh[2]] * fall ** o; t += fall ** o
        return out / t * 1.5
    big = noise(.20, .30, 2); bx, bz = noise(.13, .22, 2), noise(.13, .22, 2); lump = noise(.045, .06, 3, .6)
    xw, zw = x + bx * .030, z + bz * .030
    # upright joints cut the plan into blocks. Every block stands in or out a little and stops at its own height, which makes the tops ragged
    def joints(size, wob, sd):
        q = np.random.default_rng(sd); m = int(1.4 / size); u, v = (xw + lump * wob + .7) / size, (zw - lump * wob + .7) / size; iu, iv = np.floor(u).astype(np.int16), np.floor(v).astype(np.int16); jx, jy, o, h = q.random((m + 6, m + 6)), q.random((m + 6, m + 6)), q.uniform(-1, 1, (m + 6, m + 6)), q.uniform(-1, 1, (m + 6, m + 6)); B = np.full(sh, 9., np.float32); S = B.copy(); O = np.zeros(sh, np.float32); T = O.copy()
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                cu, cv = np.clip(iu + a, 0, m + 5), np.clip(iv + b, 0, m + 5); e = np.float32(np.hypot(iu + a + jx[cv, cu] - u, iv + b + jy[cv, cu] - v)); k = e < B; S = np.where(k, B, np.minimum(S, e)); B = np.where(k, e, B); O = np.where(k, o[cv, cu], O).astype(np.float32); T = np.where(k, h[cv, cu], T).astype(np.float32)
        return (S - B) * size, O, T
    e1, o1, h1 = joints(.125, .006, d['seed'] + 1); e2, o2, h2 = joints(.050, .004, d['seed'] + 2)
    f = np.full(sh, -9., np.float32); top = h1 * .045 + h2 * .022 + big * .03
    for i, (px, pz, w, h, lx, lz) in enumerate(d['pillars']):
        H = h * (1 + top); t = np.clip(y / H, -.2, 1.4); cx, cz = px + lx * t, pz + lz * t; s, c = np.sin(i * 1.3), np.cos(i * 1.3); u, v = (xw - cx) * c + (zw - cz) * s, -(xw - cx) * s + (zw - cz) * c
        dist = (np.abs(u) ** 2.7 + np.abs(v * (1.12 + .2 * np.sin(i * 2.1))) ** 2.7) ** (1 / 2.7) # squarish in plan: cliffs, not candles
        wide = w * (1.24 - .22 * smooth(.05, .95, t) + .05 * np.sin(t * 5 + i)); crown = np.sqrt(np.clip(1 - (np.clip(t - .80, 0, None) / .20) ** 2, 0, 1)); g = wide * (.10 + .90 * crown) - dist; g = np.minimum(g, (1 - t) * H * .8); m = .018; k = np.clip(.5 + .5 * (g - f) / m, 0, 1); f = np.float32(f * (1 - k) + g * k + m * k * (1 - k))
    f += big * .022 + o1 * .017 + o2 * .0075 + lump * .0075 + noise(.075, .15, 2) * .014
    f -= .030 * np.exp(-(e1 / .0085) ** 2) * (.35 + .65 * smooth(-.4, .5, big)) + .010 * np.exp(-(e2 / .006) ** 2)
    # beds: each course leans in towards its foot, so the one below is left as a ledge, and some hang well out
    q = np.random.default_rng(d['seed'] + 9); ed = np.cumsum(np.r_[-.14, np.clip(q.gamma(1.6, .034, 40), .014, .2)]); th = np.float32(y + x * d['dip'][0] + z * d['dip'][1] + big * .012 + lump * .006); i = np.clip(np.searchsorted(ed, th) - 1, 0, 39); t = np.float32((th - ed[i]) / (ed[i + 1] - ed[i])); of = q.uniform(-1, 1, 40)[i]; hang = q.uniform(.3, 1, 40)[i]; have = .16 + .84 * smooth(-.10, .55, noise(.17, .13, 2))
    f += np.float32((of * .0085 + (t - .55) * .019 * hang - .013 * np.exp(-((t - .02) * (ed[i + 1] - ed[i]) / .006) ** 2)) * have)
    # gutters worn down the face by rain, sharp ribs between
    gut = 1 - np.abs(noise(.030, .34, 2, .5)) * 1.7; f += np.float32((gut - .45) * .0085 * smooth(-.5, .3, noise(.18, .2, 1)))
    # hollows where the wall has fallen out, with a roof over them, and the undercut at the foot of the cliff
    for _ in range(9):
        a = q.uniform(0, 6.28); yy = q.uniform(.16, .72); row = f[int((yy - LO[1]) / VOX)]; rr = np.arange(0, .5, VOX); xs, zs = np.cos(a) * rr, np.sin(a) * rr; line = row[np.clip(((zs - LO[2]) / VOX).astype(int), 0, sh[1] - 1), np.clip(((xs - LO[0]) / VOX).astype(int), 0, sh[2] - 1)]; ins = np.nonzero(line > 0)[0]
        if len(ins): R = rr[ins[-1]]; w = q.uniform(.035, .075); u = np.hypot((x - np.cos(a) * R) , (z - np.sin(a) * R)) / w; v = (y - yy) / (w * q.uniform(1.1, 2.0)); v = np.where(v > 0, v * 1.7, v * .75); f -= np.float32(np.exp(-(u * u + v * v) ** 1.5) * w * .50)
    f -= np.float32(.016 * np.exp(-((y - .17 - big * .03) / .028) ** 2))
    # the skirt of fallen rock, all under trees
    ang = np.arctan2(z, x); D = np.hypot(x, z) / (1 + .14 * np.sin(ang * 2 + d['seed']) + .09 * np.sin(ang * 5 + 2)); sk = np.float32((d['foot'] * 1.12 * (1 - (y + .06) / .34) + big * .05 + lump * .02 - D) * .62)
    near = f.copy(); k = np.clip(.5 + .5 * (sk - f) / .03, 0, 1); f = np.float32(f * (1 - k) + sk * k + .03 * k * (1 - k)); return f, near, big, lump, sh

def mesh(name):
    f, near, big, lump, sh = block(name); lab, m = nd.label(f > 0); f = np.where((lab == 0) | (lab == np.argmax(np.bincount(lab.ravel())[1:]) + 1), f, -.004).astype(np.float32); f[0] = f[-1] = -.01; f[:, [0, -1]] = -.01; f[:, :, [0, -1]] = -.01
    V, F, _, _ = measure.marching_cubes(np.clip(f, -.02, .02), 0., allow_degenerate=False); print(name, 'raw', len(F), flush=True)
    import bpy
    solid = (f > 0).astype(np.float32); blurs = [(s, nd.gaussian_filter(solid, s / VOX)) for s in (.010, .026, .065)]; soft = nd.gaussian_filter(np.clip(f, -.03, .03), 1.3); G = np.stack(np.gradient(soft)); wide = nd.gaussian_filter(np.clip(f, -.06, .06), .016 / VOX); GW = np.stack(np.gradient(wide))
    pick = lambda a, p: nd.map_coordinates(a, p.T, order=1, mode='nearest'); parts = []
    for want in (FULL, LIGHT):
        me = bpy.data.meshes.new('k'); me.from_pydata(V.tolist(), [], F[:, ::-1].tolist()); ob = bpy.data.objects.new('k', me); bpy.context.scene.collection.objects.link(ob); mod = ob.modifiers.new('d', 'DECIMATE'); mod.ratio = want / len(F); mod.use_collapse_triangulate = True
        m2 = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); P = np.empty(len(m2.vertices) * 3, np.float32); m2.vertices.foreach_get('co', P); P = P.reshape(-1, 3); m2.calc_loop_triangles(); I = np.empty(len(m2.loop_triangles) * 3, np.int32); m2.loop_triangles.foreach_get('vertices', I); I = I.reshape(-1, 3); bpy.data.objects.remove(ob)
        nrm = -np.stack([pick(G[i], P) for i in range(3)], 1); nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-9; nw = -np.stack([pick(GW[i], P) for i in range(3)], 1); nw /= np.linalg.norm(nw, axis=1, keepdims=True) + 1e-9; up = nrm[:, 0]
        # shade: how much rock stands around a point just clear of the face, near and far
        ao = np.ones(len(P))
        for s, b in blurs: ao *= 1 - np.clip(pick(b, P + nrm * s / VOX * .8) * 1.9 - .22, 0, .72)
        w = P[:, [2, 0, 1]] * VOX + LO + VOX * .5; n = nrm[:, [2, 0, 1]]; hang = smooth(-.10, -.55, nw[:, 0]); bg, lp = pick(big, P), pick(lump, P)
        skirt = smooth(.17, .06, w[:, 1] + bg * .04); lean = nw[:, 0]; veg = smooth(.14, .62, lean + lp * .16 + bg * .10); veg = np.maximum(veg, skirt); crown = smooth(.55, .85, lean); veg = np.clip(np.maximum(veg, crown) * (1 - hang), 0, 1)
        tone = np.clip(.5 + bg * .42 + hang * .35 - (1 - ao) * .15 + lp * .12, 0, 1); parts.append((w, n, np.clip(ao * 1.12, 0, 1), veg, tone, I)); print('  ', want, len(P), len(I), 'low', P.min(0) * VOX + LO[[1, 2, 0]], 'high', P.max(0) * VOX + LO[[1, 2, 0]], 'green', veg.mean().round(2), 'shade', ao.mean().round(2), flush=True)
    return parts

def order(I, n):
    """walk the triangles so that neighbours follow each other and corners are numbered as they are first met: the steps stay small and a graphics card likes it too"""
    I = I[np.argsort(I.min(1))]; at = [[] for _ in range(n)]; [at[v].append(t) for t, T in enumerate(I) for v in T]; done = np.zeros(len(I), bool); new = np.full(n, -1); seen = 0; out = []; recent = []
    for s in range(len(I)):
        if done[s]: continue
        t = s
        while t is not None:
            done[t] = True; out.append(I[t]); recent = ([int(v) for v in I[t]] + [v for v in recent if v not in I[t]])[:18]
            for v in I[t]:
                if new[v] < 0: new[v] = seen; seen += 1
            t, best = None, -1
            for a, v in enumerate(recent):
                for q in at[v]:
                    if not done[q]:
                        sc = sum((18 - recent.index(int(x))) for x in I[q] if int(x) in recent)
                        if sc > best: best, t = sc, q
                if t is not None and a > 5: break
    return new[np.array(out)], new
def steps(a):
    """steps between neighbours, folded so small ones either way fit a byte: 0 to 254 as it is, else 255 and two bytes"""
    d = np.diff(np.r_[0, a.astype(np.int64)]); z = np.where(d < 0, -2 * d - 1, 2 * d); return b''.join(bytes([v]) if v < 255 else b'\xff' + struct.pack('<H', v) for v in z.tolist())
def pack(p):
    w, n, ao, veg, tone, I = p; I, new = order(I, len(w)); o = np.argsort(new); o = o[np.sort(new) >= 0]; w, n, ao, veg, tone = (a[o] for a in (w, n, ao, veg, tone)); s = 4095 / 1.2 # a tower 200 m high is held to 6 cm
    q = np.round((w - LO) * s).astype(int); b = b''.join(steps(q[:, i]) for i in range(3)); b += b''.join(steps(np.round(n[:, i] * 63).astype(int)) for i in range(3)); b += b''.join(steps(np.round(a * 63).astype(int)) for a in (ao, veg, tone)); return dict(n=len(w), t=len(I), s=1 / s, lo=LO.tolist()), b + steps(I.ravel())

if __name__ == '__main__':
    only = sys.argv[sys.argv.index('--only') + 1].split(',') if '--only' in sys.argv else TOWERS; head, body, raw = {}, b'', {}
    for k in only:
        for tag, p in zip(('', '_low'), mesh(k)): h, b = pack(p); h['at'] = len(body); h['len'] = len(b); head[k + tag] = h; body += b; raw[k + tag] = p; print('  ', k + tag, len(b), 'bytes', flush=True)
    j = json.dumps(head, separators=(',', ':')).encode(); open(sys.argv[1], 'wb').write(struct.pack('<I', len(j)) + j + body); print(sys.argv[1], 4 + len(j) + len(body), 'bytes')
    if '--look' in sys.argv: np.savez(sys.argv[sys.argv.index('--look') + 1], **{f'{k}_{i}': a for k, p in raw.items() for i, a in enumerate(p)})

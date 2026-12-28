# Builds every model in build.py, works out how much sky reaches each corner, and packs the lot: models/camp.bin
#   python3 pack.py [rays 64] [only these ...]        about a minute. Needs numpy and bpy (for its ray caster)
import sys, json, struct, time, numpy as np; from multiprocessing import Pool; import kit, build
import bpy; from mathutils.bvhtree import BVHTree; from mathutils import Vector
def crack(parts, whole=False):      # what flies as one piece. Poles and bags stay whole; walls and roof sheets are cracked into ragged slabs about a stride across
    out = []; r = np.random.default_rng(3); n = 0
    for g in sorted({p['g'] for p in parts}):
        P = [p for p in parts if p['g'] == g]; n += 1
        if whole or P[0]['stay']: [out.append(dict(p, c=0)) for p in P]; continue
        V = np.vstack([p['V'] for p in P]); m = V.mean(0); _, sv, ax = np.linalg.svd(V - m, full_matrices=False); q = (V - m) @ ax.T; e = np.ptp(q, 0)
        if e[1] < 1.45 and not (P[0]['loose'] and e[0] > 1.9): [out.append(dict(p, c=n)) for p in P]; continue
        k = [max(1, round(e[i] / 1.15)) for i in (0, 1)]; S = np.array([(q[:, 0].min() + (i + .5 + r.uniform(-.34, .34)) * e[0] / k[0], q[:, 1].min() + (j + .5 + r.uniform(-.34, .34)) * e[1] / k[1]) for i in range(k[0]) for j in range(k[1])])
        for p in P:
            c = ((p['V'][p['F']].mean(1) - m) @ ax.T)[:, :2]; w = np.argmin(((c[:, None] - S[None]) ** 2).sum(-1), 1)
            for i in np.unique(w): u, f = np.unique(p['F'][w == i], return_inverse=True); out.append(dict(p, F=f.reshape(-1, 3), c=n + int(i), **{a: p[a][u] for a in ('V', 'N', 'UV', 'T', 'L')}))
        n += len(S)
    ids = {c: i for i, c in enumerate(sorted({p['c'] for p in out} | {0}))}      # 0 is whatever stays put
    for p in out: p['c'] = ids[p['c']]
    return out
def bake(name, n=64):
    parts, o = kit.MODELS[name](); parts = crack(parts, o.get('whole')); solid = [p for p in parts if not p['loose']]; V = np.vstack([p['V'] for p in parts]); N = np.vstack([p['N'] for p in parts]); base = 0; F = []
    for p in parts: p['b'] = base; base += len(p['V'])
    for p in solid: F.append(p['F'] + p['b'])
    F = np.vstack(F); g = 60; y0 = o.get('ground', 0); G = np.array([(-g, y0, -g), (-g, y0, g), (g, y0, g), (g, y0, -g)], float); tree = BVHTree.FromPolygons(np.vstack([V, G]).tolist(), np.vstack([F, [(base, base + 1, base + 2), (base, base + 2, base + 3)]]).tolist()); r = np.random.default_rng(1); u, v = (np.arange(n) + .5) / n, (np.arange(n) * .618034) % 1; D = np.c_[np.sqrt(u) * np.cos(2 * np.pi * v), np.sqrt(u) * np.sin(2 * np.pi * v), np.sqrt(1 - u)]; far = 5.0
    key, inv = np.unique(np.round(np.c_[V, N], 2), axis=0, return_inverse=True); inv = inv.reshape(-1); ao = np.zeros(len(key))
    for i, k in enumerate(key):
        d = k[3:] / max(np.linalg.norm(k[3:]), 1e-9); s, t = kit.frame(d); p = Vector((k[:3] + d * .025).tolist()); p.y = max(p.y, y0 + .02); a = 0.
        for q in D @ np.array([s, t, d]):
            _, _, who, h = tree.ray_cast(p, Vector(q.tolist()), far)
            a += 1. if h is None else .80 if who >= len(F) else .10 + .75 * min(1., h / far) ** 1.1      # open ground gives back light of its own, and nothing in the shade is quite black
        ao[i] = a / n
    ao = np.clip(ao[inv], .04, 1); L = np.concatenate([p['L'] for p in parts]); UV = np.vstack([p['UV'] for p in parts]); T = np.vstack([p['T'] for p in parts]); C = np.concatenate([np.full(len(p['V']), p['c']) for p in parts]); out = []
    for keep in (lambda p: not p['loose'] and not p['fine'], lambda p: not p['loose'] and p['fine'], lambda p: p['loose'] and not p['fine'], lambda p: p['loose'] and p['fine']): out.append(np.vstack([p['F'] + p['b'] for p in parts if keep(p)] or [np.zeros((0, 3), int)]))
    return name, V, N, UV, T, L, ao, C, out
def job(a): t = time.time(); r = bake(*a); return r, time.time() - t
if __name__ == '__main__':
    a = sys.argv[1:]; n = int(a[0]) if a and a[0].isdigit() else 64; only = [x for x in a if not x.isdigit()]; head, blob = [], b''; pad = lambda b: b + b'\0' * (-len(b) % 4)
    with Pool(4) as pool: res = pool.map(job, [(k, n) for k in kit.MODELS if not only or k in only], 1)
    for (name, V, N, UV, T, L, ao, C, out), t in res:
        # corners that match in every way are shared
        q = np.c_[np.round(V, 4), np.round(N * 127), np.round(UV, 3), np.round(T, 2), L, np.round(ao, 2), C]; F = np.vstack(out); _, first, inv = np.unique(q, axis=0, return_index=True, return_inverse=True); F = inv.reshape(-1)[F]; ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2]); cnt = np.cumsum([0] + [len(x) for x in out]); cuts = [int(ok[cnt[i]:cnt[i + 1]].sum()) for i in range(4)]; F = F[ok]; used, F = np.unique(F, return_inverse=True); F = F.reshape(-1, 3); idx = first[used]; V, N, UV, T, L, ao, C = V[idx], N[idx], UV[idx], T[idx], L[idx], ao[idx], C[idx]; assert len(V) < 65536, name
        lo = V.min(0); s = float((V - lo).max()); tl = UV.min(0); ts = float((UV - tl).max()) or 1; o0 = len(blob); top = max(1., float(T.max()))
        blob += np.round((V - lo) / s * 65535).astype(np.uint16).tobytes(); blob = pad(blob); blob += np.c_[np.round(np.clip(N, -1, 1) * 127), L].astype(np.int8).tobytes(); blob += np.round((UV - tl) / ts * 65535).astype(np.uint16).tobytes(); blob += np.round(np.c_[np.sqrt(np.clip(T / 2, 0, 1)), ao] * 255).astype(np.uint8).tobytes(); blob += C.astype(np.uint16).tobytes(); blob += F.astype(np.uint16).tobytes(); blob = pad(blob)
        head.append(dict(k=name, n=len(V), c=int(C.max()) + 1, t=cuts, o=o0, lo=[round(float(x), 5) for x in lo], s=round(s, 6), tl=[round(float(x), 5) for x in tl], ts=round(ts, 6))); print('%-9s %6d corners %6d triangles %4d pieces %s  %.1f s  shade %.2f' % (name, len(V), len(F), C.max() + 1, cuts, t, ao.mean()))
    h = json.dumps(head, separators=(',', ':')).encode(); h += b' ' * (-len(h) % 4); open(kit.__file__.rsplit('/', 1)[0] + '/../../models/camp.bin', 'wb').write(struct.pack('<I', len(h)) + h + blob); print(len(blob) >> 10, 'kB,', sum(sum(x['t']) for x in head), 'triangles')

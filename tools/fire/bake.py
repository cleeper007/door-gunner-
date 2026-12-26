"""python3 bake.py <boom|napalm|flame> <out.npz> [cells across] [seed]   see sim.py"""
import sys, time, numpy as np
from sim import *
kind, out = sys.argv[1:3]; nc = int(sys.argv[3]) if len(sys.argv) > 3 else 128; seed = int(sys.argv[4]) if len(sys.argv) > 4 else 1
N = int(os.environ.get('CELL', 256)); rng = np.random.default_rng(seed)
def grid(W, D, H): dx = W / nc; n = [int(round(q / dx / 8)) * 8 for q in (W, D, H)]; return Sim(*n, dx)
def axes(s): return [((np.arange(n) + .5 - n / 2) * s.dx).astype(F) for n in s.n[:2]] + [((np.arange(s.n[2]) + .5) * s.dx).astype(F)]
def kick(s, m, vx, vy, vz):
    s.u[1:-1] += .5 * ((m * vx)[1:] + (m * vx)[:-1]); s.v[:, 1:-1] += .5 * ((m * vy)[:, 1:] + (m * vy)[:, :-1]); s.w[:, :, 1:-1] += .5 * ((m * vz)[:, :, 1:] + (m * vz)[:, :, :-1])
frames = []; crops = []; t0 = time.time()
def keep(s, crop, *a, **k): frames.append(frame(s, crop, N, *a, **k)); crops.append(crop)
def run(s, L, ex, stepf, cropf, shot, grow=None):
    """frame f is taken at L*(f/63)**ex"""
    t = 0.
    for f in range(64):
        if grow and t > grow[0]: s = regrid(s, *grow[1]); grow = None; print('regrid', f)
        T = L * (f / 63) ** ex + 1e-3
        while t < T - 1e-6:
            sp = max(np.abs(s.u).max(), np.abs(s.w).max(), 1.); dt = min(.028, 3.2 * s.dx / sp, T - t); stepf(s, t, dt); t += dt
        shot(s, cropf(t / L), t)
        if f % 8 == 0: print(kind, f, '%.2f' % t, '%.0fs' % (time.time() - t0), 'T', s.T.max(), 'S', s.S.max(), 'F', s.F.sum() * s.dx ** 3, flush=True)

if kind == 'boom':  # petrol going up: a lumpy ball that rolls over into a black mushroom
    s = grid(15, 11, 13); X, Y, Z = np.meshgrid(*axes(s), indexing='ij'); c = 1 / s.dx
    n1 = noise(s.n, 1.5 * c, rng); n2 = noise(s.n, .55 * c, rng); r = np.sqrt(X * X * .85 + Y * Y + (Z - .5) ** 2) + n1 * .42 + n2 * .16; m = np.clip((2.5 - r) / .35, 0, 1).astype(F)
    n3 = noise(s.n, .30 * c, rng); s.F[:] = m * np.clip(2.1 + .9 * n1 + .7 * n2, .2, 5); s.T[:] = m * .8; s.S[:] = m * np.clip(.7 + 1.1 * n2 + 1.1 * n3, 0, 5); R = np.sqrt(X * X + Y * Y + Z * Z) + .3; k = np.clip(1 + .75 * n1, .1, 3) * np.minimum(R / 2.2, 1)
    kick(s, np.clip((3.2 - r) / .8, 0, 1), 15 * k * X / R, 15 * k * Y / R, 15 * k * Z / R + 3 * k); kick(s, np.clip((3.2 - r) / .8, 0, 1), 3.4 * noise(s.n, .45 * c, rng), 3.4 * n3, 3.4 * n2)
    st = lambda s, t, dt: s.step(dt, 14.5, 7. if t < 1. else 5., .34, 1.5, 1.6, 1.55 * np.exp(-t * 1.6), weigh=.25)
    crop = lambda q: (0., 0., 8.6 + 15.4 * min(1, q * 1.3) ** .75)
    run(s, 3.9, 1.55, st, crop, lambda s, c, t: keep(s, c, 2.6, 2.6, p=3.6), (.34, (27, 19, 25, nc)))
if kind == 'napalm':  # jellied petrol thrown forward along the ground: a long rolling wall
    s = grid(42, 19, 27); X, Y, Z = np.meshgrid(*axes(s), indexing='ij'); c = 1 / s.dx
    n1 = noise(s.n, 1.7 * c, rng); n2 = noise(s.n, .6 * c, rng); lob = np.zeros(s.n, F)
    for i in range(11): x = -9.5 + i * 1.9 + rng.uniform(-.7, .7); q = rng.uniform(1.0, 2.1); lob = np.maximum(lob, np.clip((q - np.sqrt((X - x) ** 2 + (Y - rng.uniform(-1.6, 1.6)) ** 2 + (Z - rng.uniform(.2, 1.)) ** 2 * 1.3) - n1 * .35 - n2 * .15) / .35, 0, 1))
    n3 = noise(s.n, .32 * c, rng); s.F[:] = lob * np.clip(2.1 + .9 * n1 + .7 * n2, .2, 5); s.T[:] = lob * .8; s.S[:] = lob * np.clip(.7 + 1.1 * n2 + 1.1 * n3, 0, 5); k = np.clip(1 + .8 * n1, .1, 3)
    kick(s, lob, 5 * k * np.tanh(X / 5) + 6 * n2 * .4, 7 * k * np.tanh(Y), 11 * k); kick(s, lob, 3.4 * noise(s.n, .45 * c, rng), 3.4 * n3, 3.4 * n2)
    pool = (np.exp(-(X / 9.5) ** 6 - (Y / 2.2) ** 4) * np.clip(1.1 - Z / .7, 0, 1) * np.clip(.3 + 1.3 * n1, 0, 2.5)).astype(F)
    def st(s, t, dt):
        q = min(1, t / .5) * (1 - .55 * min(1, t / 4.6)); s.F += dt * 5.5 * pool * q; s.T = np.maximum(s.T, pool * .8 * q)
        s.step(dt, 13., 6.5 if t < 1. else 5., .32, 1.35, 1.6, 1.35 * np.exp(-t * 1.6) + .12, weigh=.2)
    crop = lambda q: (0., 0., 25 + 9 * min(1, q * 1.4) ** .8)
    run(s, 4.8, 1.4, st, crop, lambda s, c, t: keep(s, c, 2.4, 2.5, p=3.6))
if kind == 'flame':  # a burning pool that loops: ragged tongues with soot rolling off the top
    s = grid(9.6, 6.4, 10.4); X, Y, Z = np.meshgrid(*axes(s), indexing='ij'); c = 1 / s.dx; L = 3.2; pts = []
    for i in range(13): a = rng.uniform(0, 6.28); q = np.sqrt(rng.uniform(0, 1)); pts.append((q * np.cos(a) * 1.9, q * np.sin(a) * 1., rng.uniform(.25, .55), rng.uniform(.5, 1.3), rng.uniform(3, 9), rng.uniform(0, 6)))
    n1 = noise(s.n, .5 * c, rng)
    def st(s, t, dt):
        src = np.zeros(s.n, F); K = min(8, s.n[2])
        for x, y, q, a, w, p in pts: e = np.exp(-(((X - x - .12 * np.sin(t * w * .7 + p)) ** 2 + (Y - y) ** 2) / q ** 2 + (Z / .22) ** 2)); src += e * a * (.75 + .35 * np.sin(t * w + p))
        src *= np.clip(1 + .4 * n1, .2, 2); s.F += dt * 6.5 * src; s.T = np.maximum(s.T, np.minimum(src, 1) * .75)
        s.step(dt, 7.5, 5.6, .8, 5., 1.0, .3, wind=.35, weigh=.1, lim=90)
    t = 0.
    while t < 3.: dt = min(.02, 3 * s.dx / max(np.abs(s.w).max(), 1.)); st(s, t, dt); t += dt
    base = t; X_ = 12; fr = []
    for f in range(64 + X_):
        T = base + L * f / 64
        while t < T - 1e-6: dt = min(.02, 3 * s.dx / max(np.abs(s.w).max(), 1.), T - t); st(s, t, dt); t += dt
        fr.append(frame(s, (0., 0., 7.0), N, 1.9, 3.1, p=3.2))
        if f % 8 == 0: print(kind, f, '%.0fs' % (time.time() - t0), s.T.max(), s.S.max(), np.abs(s.w).max(), flush=True)
    for f in range(64):  # the last frames melt into the ones before the first
        a = fr[f + X_]; k = (f - (64 - X_)) / X_
        if k >= 0: b = fr[f - (64 - X_)]; a = {q: a[q] * (1 - k) + b[q] * k for q in a}
        frames.append(a); crops.append((0., 0., 7.0))
np.savez_compressed(out, crops=np.array(crops, F), **{k: np.stack([f[k] for f in frames]).astype(np.float16) for k in frames[0]}); print('done %.0fs' % (time.time() - t0))

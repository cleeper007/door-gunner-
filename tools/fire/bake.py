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
    for f in range(0, 64, int(os.environ.get('SKIP', 1))):
        if grow and t > grow[0]: s = regrid(s, *grow[1]); grow = None; print('regrid', f)
        T = L * (f / 63) ** ex + 1e-3
        while t < T - 1e-6:
            sp = max(np.abs(s.u).max(), np.abs(s.w).max(), 1.); dt = min(.028, 3.2 * s.dx / sp, T - t); stepf(s, t, dt); t += dt
        shot(s, cropf(t / L), t)
        if f % 9 == 0: print(kind, f, '%.2f' % t, '%.0fs' % (time.time() - t0), 'T', s.T.max(), 'S', s.S.max(), 'F', s.F.sum() * s.dx ** 3, flush=True)

if kind == 'boom':  # petrol going up: a lumpy ball that rolls over into a black mushroom
    s = grid(15, 11, 13); X, Y, Z = np.meshgrid(*axes(s), indexing='ij'); c = 1 / s.dx
    n1 = noise(s.n, 1.5 * c, rng); n2 = noise(s.n, .55 * c, rng); r = np.sqrt(X * X * .85 + Y * Y + (Z - .5) ** 2) + n1 * .42 + n2 * .16; m = np.clip((2.5 - r) / .35, 0, 1).astype(F)
    n3 = noise(s.n, .30 * c, rng); s.F[:] = m * np.clip(2.1 + .9 * n1 + .7 * n2, .2, 5); s.T[:] = m * .8; s.S[:] = m * np.clip(.7 + 1.1 * n2 + 1.1 * n3, 0, 5); R = np.sqrt(X * X + Y * Y + Z * Z) + .3; k = np.clip(1 + .75 * n1, .1, 3) * np.minimum(R / 2.2, 1)
    kick(s, np.clip((3.2 - r) / .8, 0, 1), 15 * k * X / R, 15 * k * Y / R, 15 * k * Z / R + 3 * k); kick(s, np.clip((3.2 - r) / .8, 0, 1), 3.4 * noise(s.n, .45 * c, rng), 3.4 * n3, 3.4 * n2)
    st = lambda s, t, dt: s.step(dt, 14.5, 7. if t < 1. else 5., .34, 1.5, 1.6, 1.55 * np.exp(-t * 1.6), weigh=.25)
    crop = lambda q: (0., 0., 8.6 + 15.4 * min(1, q * 1.3) ** .75)
    run(s, 3.9, 1.55, st, crop, lambda s, c, t: keep(s, c, 2.6, 2.6, p=3.6), (.34, (27, 19, 25, nc)))
if kind == 'napalm':  # jellied petrol thrown forward along the ground: a long, low, rolling wall of fire under black smoke
    WD, HT = 46., 23.; P = lambda k, d: float(os.environ.get(k, d)); s = grid(50, 15, 26); X, Y, Z = np.meshgrid(*axes(s), indexing='ij'); c = 1 / s.dx
    n1 = noise(s.n, 1.7 * c, rng); n2 = noise(s.n, .7 * c, rng); n3 = noise(s.n, .4 * c, rng); lob = np.zeros(s.n, F)
    for i in range(24): x = -16 + i * 1.39 + rng.uniform(-.8, .8); q = rng.uniform(.9, 2.1) * (1 - .35 * abs(x / 18) ** 3); lob = np.maximum(lob, np.clip((q - np.sqrt((X - x) ** 2 + (Y - rng.uniform(-1.8, 1.8)) ** 2 + (Z - rng.uniform(.1, 1.)) ** 2 * 1.4) - n1 * .35 - n2 * .2) / .4, 0, 1))
    s.F[:] = lob * np.clip(P('FUEL', 1.1) * (1 + .45 * n1 + .35 * n2), .1, 5); s.T[:] = lob * .8; s.S[:] = lob * np.clip(.35 + .5 * n2 + .5 * n3, 0, 5); k = np.clip(1 + .8 * n1, .1, 3)
    kick(s, lob, 6 * k * np.tanh(X / 9) + 3 * n2, 6 * k * np.tanh(Y), P('UP', 5) * k); kick(s, lob, 3.4 * noise(s.n, .5 * c, rng), 3.4 * n3, 3 * n2)
    pool = (np.exp(-(X / 17.5) ** 8 - (Y / 2.3) ** 4) * np.clip(1.1 - Z / .8, 0, 1) * np.clip(.35 + 1.2 * n1 + .5 * n2, 0, 2.5)).astype(F); gust = [[noise(s.n, q * c, rng) for i in range(3)] for q in (2., .9)]
    def st(s, t, dt):
        q = min(1, t / .4) * (1 - .5 * min(1, t / 4.6)); s.F += dt * P('POOL', 4.5) * pool * q; s.T = np.maximum(s.T, pool * .7 * q); g = P('GUST', 26) * dt * np.clip(s.T * 3, 0, 1) * np.minimum(Z / 2, 1)
        for n, (gx, gy, gz) in enumerate(gust): r = [np.sin(t * (1.5 + 1.3 * n) + i * 2.1) for i in range(3)]; f = 1 - .25 * n; kick(s, g * f, r[0] * gx + r[1] * gy, r[1] * gz + r[2] * gx, .5 * (r[2] * gy + r[0] * gz))
        s.step(dt, P('BUOY', 11), P('CURL', 6), P('COOL', 1.6), P('BURN', 1.8), P('SOOT', 0.55), P('EXP', .9) * np.exp(-t * 1.6) + .05, weigh=.2, wind=.6)
    crop = lambda q: (0., 0., WD)
    run(s, 4.8, 1.4, st, crop, lambda s, c, t: keep(s, c, P('KS', 1.1), P('KE', 1.9), p=P('PW', 2), asp=WD / HT, kf=P('KF', 2.2)))
if kind == 'flame':  # a strip of burning ground that loops: a ragged low band, licks that stretch and tear off the top
    WD, HT = 12., 5.; dx = 13. / nc; s = Sim(*[int(round(q / dx / 8)) * 8 for q in (13., 5.2, 8.4)], dx, line=True); X, Y, Z = np.meshgrid(*axes(s), indexing='ij'); c = 1 / dx; L = 3.6; nx, ny, nz = s.n
    P = lambda k, d: float(os.environ.get(k, d))
    # where it burns: patches along the strip that swell and die, thinner towards both ends
    M = 26; pts = [(-5.6 + 11.2 * (i + rng.uniform(.1, .9)) / M, rng.normal(0, .55), rng.uniform(.22, .62), rng.uniform(.35, 1.25), rng.uniform(1.2, 4.2), rng.uniform(0, 6.28)) for i in range(M)]
    x1, y1, z1 = axes(s); K = max(3, int(.35 / dx)); G2 = [np.exp(-((x1[:, None] - x) ** 2 + ((y1[None] - y) * .8) ** 2) / q ** 2).astype(F) for x, y, q, a, w, p in pts]
    ends = np.clip((6.0 - np.abs(x1)) / 1.6, 0, 1)[:, None]; grit = noise((nx, ny, 8), .22 * c, rng)[:, :, 3]
    gust = [[noise(s.n, q * c, rng) for i in range(3)] for q in (.9, .38)]  # eddies in the air that pull the flames into points and tear them
    def st(s, t, dt):
        e = sum(g * a * max(0., .55 + .6 * np.sin(t * w + p) + .25 * np.sin(t * w * 2.7 + p * 3)) for g, (x, y, q, a, w, p) in zip(G2, pts)) * ends * np.clip(1 + .7 * grit, 0, 2.5)
        k = np.exp(-(z1[:K] / .16) ** 2)[None, None]; s.F[:, :, :K] += dt * P('FUEL', 6.4) * e[:, :, None] * k; s.T[:, :, :K] = np.maximum(s.T[:, :, :K], np.minimum(e[:, :, None] * k * 1.6, 1) * .7)
        g = P('GUST', 30) * dt * np.clip(s.T * 4, 0, 1) * np.minimum(Z / 1.2, 1)
        for n, (gx, gy, gz) in enumerate(gust): r = [np.sin(t * (2.1 + 1.7 * n) + i * 2.1) for i in range(3)]; f = 1 - .3 * n; kick(s, g * f, r[0] * gx + r[1] * gy, r[1] * gz + r[2] * gx, .5 * (r[2] * gy + r[0] * gz))
        s.step(dt, P('BUOY', 20), P('CURL', 5), P('COOL', 6), P('BURN', 3), P('SOOT', .14), P('EXP', 0), wind=P('WIND', 2), weigh=.1, lim=120)
    shot = lambda: frame(s, (0., 0., WD), N, P('KS', 1.1), P('KE', 2.2), p=P('PW', 2), asp=WD / HT, kf=P('KF', 5.))
    def to(T):
        global t
        while t < T - 1e-6: dt = min(.02, 2.6 * dx / max(np.abs(s.w).max(), 1.), T - t); st(s, t, dt); t += dt
    t = 0.; X_ = 12; fr = []; base = P('BASE', 1.8); FN = int(P('FRAMES', 64)); to(base)
    for f in range(FN + (X_ if FN == 64 else 0)):
        to(base + L * f / 64); fr.append(shot())
        if f % 8 == 0: h = fr[-1]['heat']; print(kind, f, '%.0fs' % (time.time() - t0), 'T', s.T.max(), 'S', s.S.max(), 'w', np.abs(s.w).max(), 'heat', np.percentile(h[h > .02], [50, 90, 99]).round(2), 'top', [round(float((1 - np.argmax((h.max(1) if q else np.median(h, 1)) > .12) / N) * HT), 1) for q in (0, 1)], flush=True)
    for f in range(FN):  # the last frames melt into the ones before the first
        a = fr[f + (X_ if FN == 64 else 0)]; k = (f - (64 - X_)) / X_
        if FN == 64 and k >= 0: b = fr[f - (64 - X_)]; a = {q: a[q] * (1 - k) + b[q] * k for q in a}
        frames.append(a); crops.append((0., 0., WD))
np.savez_compressed(out, crops=np.array(crops, F), **{k: np.stack([f[k] for f in frames]).astype(np.float16) for k in frames[0]}); print('done %.0fs' % (time.time() - t0))

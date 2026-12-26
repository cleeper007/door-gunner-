"""python3 burst.py <out.npz> [cells] : a shell going off in soil. Clods fly out in jets and shed dust; the dust hangs, the clods fall."""
import sys, numpy as np
from sim import *
out = sys.argv[1]; G_ = int(sys.argv[2]) if len(sys.argv) > 2 else 144; N = int(os.environ.get('CELL', 256)); rng = np.random.default_rng(4); L = 2.9; EX = 1.6; WD = 24.
wid = lambda q: 7.5 + (WD - 7.5) * min(1, q * 2.1) ** .55
u = rng.uniform; P = []; V = []; R0 = []; GR = []; M = []; DR = []
def add(p, v, r, grow, m, drag): P.append(p); V.append(v); R0.append(r); GR.append(grow); M.append(m); DR.append(drag)
for j in range(96):  # jets: everything in one leaves together, slower at the root, so it draws out into a streak
    th = abs(rng.normal(0, .46)) + (.35 if j % 3 == 0 else 0); th = min(th, 1.32); a = u(0, 6.283); d = np.array([np.sin(th) * np.cos(a), np.sin(th) * np.sin(a), np.cos(th)]); sp = u(12, 24) * (1.12 - .45 * th) * (1.25 if j % 9 == 0 else 1); n = int(u(130, 260)); w = u(.6, 1.5)
    for i in range(n):
        k = u(.06, 1) ** .8; s = d * sp * k + rng.normal(0, .55, 3) * w; o = np.array([u(-.7, .7), u(-.7, .7), .1]); big = rng.random() < .22
        if big: add(o, s * 1.08, u(.05, .13), .02, u(.8, 2.0), .35)     # clods
        else: add(o, s, u(.07, .17), u(.16, .40) * (1.2 - .5 * k), u(.35, 1.) * (1.15 - .5 * k), u(.55, 1.25))   # earth breaking up into dust
for i in range(4200):  # the cloud at the middle, and a skirt running out along the ground
    a = u(0, 6.283)
    if i % 2: s = u(2, 17); add([0, 0, u(.1, .5)], [np.cos(a) * s, np.sin(a) * s, u(.0, 2.4)], u(.2, .45), u(.45, .85), u(.2, .5), 3.1)
    else: s = u(0, 9); add([np.cos(a) * .8, np.sin(a) * .8, u(.1, 1.2)], [np.cos(a) * s * .55, np.sin(a) * s * .55, u(2, 17)], u(.2, .45), u(.4, .85), u(.15, .5), 2.0)
P, V, R0, GR, M, DR = [np.array(q, float) for q in (P, V, R0, GR, M, DR)]; X = P.copy(); print(len(P), 'bits')
@njit(parallel=False, fastmath=True)
def splat(X, r, m, n, dx, cx, D, vel, VX, VZ, K, dk):
    for i in range(len(X)):
        x = X[i, 0] / dx + cx; y = X[i, 1] / dx + cx; z = X[i, 2] / dx - .5; s = max(r[i] / dx, .55); R = int(2.1 * s) + 1; w = m[i] / (s * dx) ** 1.55; a = int(x); b = int(y); c = int(z)
        for ii in range(max(a - R, 0), min(a + R + 1, n)):
            for jj in range(max(b - R, 0), min(b + R + 1, n)):
                for kk in range(max(c - R, 0), min(c + R + 1, n)):
                    q = ((ii - x) ** 2 + (jj - y) ** 2 + (kk - z) ** 2) / (s * s)
                    if q < 4.4: g = w * np.exp(-q * 1.1); D[ii, jj, kk] += g; K[ii, jj, kk] += g * dk[i]; VX[ii, jj, kk] += g * vel[i, 0]; VZ[ii, jj, kk] += g * vel[i, 2]
light = np.array([-.72, -.40, .56]); light /= np.linalg.norm(light); fr = []; crops = []; t = 0.
nz = noise((G_, G_, G_), 5, rng); wind = np.array([.9, .3, 0])
for f in range(64):
    T = L * (f / 63) ** EX + .012
    while t < T - 1e-6: dt = min(.01, T - t); V += dt * (np.array([0, 0, -9.8]) * np.where(DR < 1, 1.6, .10 + .55 * np.exp(-t * 2.2))[:, None] - (V - wind * (DR > 1)[:, None] * min(1, t)) * DR[:, None]); X += V * dt; h = X[:, 2] < .04; X[h, 2] = .04; V[h] *= [.6, .6, 0]; t += dt
    wd = wid(t / L); dx = wd * 1.04 / G_; D = np.zeros((G_,) * 3, F); VX = np.zeros_like(D); Kd = np.zeros_like(D); VZ = np.zeros_like(D); r = R0 + GR * (np.sqrt(t + .02) - .10).clip(0) * 1.6; dust = DR > 1; m = M * np.where(dust, .030 * np.exp(-t * .62), .055 * (X[:, 2] > .05))
    splat(X, r, m, G_, dx, G_ / 2 - .5, D, V, VX, VZ, Kd, (~dust).astype(float)); VX /= D + 1e-6; VZ /= D + 1e-6
    D *= np.clip(1 + .42 * nz, .15, 2.4); sig = (D * 3.4).astype(F); il = np.exp(-shade(sig, light, dx)); il = .75 * il + .25 * np.exp(-.25 * -np.log(np.maximum(il, 1e-6))); il *= 1 - .62 * np.clip(Kd / (D / np.clip(1 + .42 * nz, .15, 2.4) + 1e-6) * 1.4, 0, 1); em = np.zeros_like(D)
    if t < .16: gx = (np.arange(G_) + .5 - G_ / 2) * dx; gz = (np.arange(G_) + .5) * dx; em = (np.exp(-((gx[:, None, None] ** 2 + gx[None, :, None] ** 2 + (gz[None, None, :] - .5) ** 2) / 1.5 ** 2)) * 9 * (1 - t / .16) ** 2 * np.clip(1 + nz, 0, 3)).astype(F)
    o = march(sig, em, il.astype(F), VX, VZ, (G_ - wd / dx) / 2, 0., wd / dx, N * 2, dx).reshape(N, 2, N, 2, 5).mean((1, 3)); a = np.maximum(o[..., 2], 1e-4); g = np.maximum(a, .02); fr.append(dict(heat=o[..., 0], light=o[..., 1] / a, alpha=o[..., 2], mx=o[..., 3] / g / wd, my=o[..., 4] / g / wd)); crops.append((0., 0., wd))
    if f % 16 == 0: print(f, '%.2f' % t, a.max(), flush=True)
np.savez_compressed(out, crops=np.array(crops, F), **{k: np.stack([f[k] for f in fr]).astype(np.float16) for k in fr[0]})

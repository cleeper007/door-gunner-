"""Combustion solver and flipbook renderer for the fire and smoke sheets.

  python3 sim.py <boom|napalm|flame> <out dir> [cells across] [seed]

MAC grid, MacCormack advection, vorticity confinement, exact DCT pressure solve. Fuel burns into heat and soot;
soot is lit from the left and fire is seen through the soot in front of it. Writes 64 frames as a .npz with
heat, light, alpha and screen motion (cells of the sheet per frame) plus the crop of every frame.
"""
import sys, os, time, numpy as np
from numba import njit, prange, set_num_threads
from scipy.fft import dctn, idctn
from scipy.ndimage import gaussian_filter, zoom
NT = int(os.environ.get('NT', 4)); set_num_threads(NT)
F = np.float32

@njit(fastmath=True, inline='always')
def samp(a, x, y, z):
    nx, ny, nz = a.shape
    x = min(max(x, 0.), nx - 1.001); y = min(max(y, 0.), ny - 1.001); z = min(max(z, 0.), nz - 1.001)
    i = int(x); j = int(y); k = int(z); fx = x - i; fy = y - j; fz = z - k
    c00 = a[i, j, k] * (1 - fz) + a[i, j, k + 1] * fz; c01 = a[i, j + 1, k] * (1 - fz) + a[i, j + 1, k + 1] * fz
    c10 = a[i + 1, j, k] * (1 - fz) + a[i + 1, j, k + 1] * fz; c11 = a[i + 1, j + 1, k] * (1 - fz) + a[i + 1, j + 1, k + 1] * fz
    return (c00 * (1 - fy) + c01 * fy) * (1 - fx) + (c10 * (1 - fy) + c11 * fy) * fx

@njit(fastmath=True, inline='always')
def velat(u, v, w, x, y, z):  # position in cell-centre index space
    return samp(u, x + .5, y, z), samp(v, x, y + .5, z), samp(w, x, y, z + .5)

@njit(parallel=True, fastmath=True)
def sl(q, u, v, w, h, ox, oy, oz, out):
    nx, ny, nz = q.shape
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz):
                x = i - ox; y = j - oy; z = k - oz
                a, b, c = velat(u, v, w, x, y, z)
                a, b, c = velat(u, v, w, x - a * h * .5, y - b * h * .5, z - c * h * .5)
                out[i, j, k] = samp(q, i - a * h, j - b * h, k - c * h)

@njit(parallel=True, fastmath=True)
def fixup(q, f, b, u, v, w, h, ox, oy, oz, out, amt):
    nx, ny, nz = q.shape
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz):
                x = i - ox; y = j - oy; z = k - oz
                a, bb, c = velat(u, v, w, x, y, z)
                a, bb, c = velat(u, v, w, x - a * h * .5, y - bb * h * .5, z - c * h * .5)
                X = min(max(i - a * h, 0.), nx - 1.001); Y = min(max(j - bb * h, 0.), ny - 1.001); Z = min(max(k - c * h, 0.), nz - 1.001)
                I = int(X); J = int(Y); K = int(Z); lo = 1e9; hi = -1e9
                for d in range(8):
                    e = q[I + (d & 1), J + (d >> 1 & 1), K + (d >> 2)]
                    lo = min(lo, e); hi = max(hi, e)
                out[i, j, k] = min(max(f[i, j, k] + amt * .5 * (q[i, j, k] - b[i, j, k]), lo), hi)

def advect(q, u, v, w, h, off=(0, 0, 0), amt=1.):
    f = np.empty_like(q); b = np.empty_like(q); o = np.empty_like(q)
    sl(q, u, v, w, h, *off, f); sl(f, u, v, w, -h, *off, b); fixup(q, f, b, u, v, w, h, *off, o, amt); return o

@njit(parallel=True, fastmath=True)
def confine(u, v, w, eps, dt, lim):
    nx = v.shape[0]; ny = u.shape[1]; nz = u.shape[2]
    U = np.empty((nx, ny, nz), np.float32); V = np.empty_like(U); W = np.empty_like(U); wx = np.zeros_like(U); wy = np.zeros_like(U); wz = np.zeros_like(U); m = np.zeros_like(U)
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz):
                U[i, j, k] = .5 * (u[i, j, k] + u[i + 1, j, k]); V[i, j, k] = .5 * (v[i, j, k] + v[i, j + 1, k]); W[i, j, k] = .5 * (w[i, j, k] + w[i, j, k + 1])
    for i in prange(1, nx - 1):
        for j in range(1, ny - 1):
            for k in range(1, nz - 1):
                a = .5 * (W[i, j + 1, k] - W[i, j - 1, k] - V[i, j, k + 1] + V[i, j, k - 1]); b = .5 * (U[i, j, k + 1] - U[i, j, k - 1] - W[i + 1, j, k] + W[i - 1, j, k]); c = .5 * (V[i + 1, j, k] - V[i - 1, j, k] - U[i, j + 1, k] + U[i, j - 1, k])
                wx[i, j, k] = a; wy[i, j, k] = b; wz[i, j, k] = c; m[i, j, k] = (a * a + b * b + c * c) ** .5
    for i in prange(2, nx - 2):
        for j in range(2, ny - 2):
            for k in range(2, nz - 2):
                a = m[i + 1, j, k] - m[i - 1, j, k]; b = m[i, j + 1, k] - m[i, j - 1, k]; c = m[i, j, k + 1] - m[i, j, k - 1]; l = (a * a + b * b + c * c) ** .5 + 1e-5
                a /= l; b /= l; c /= l; s = eps * dt * min(1., lim / (m[i, j, k] + 1e-5))
                U[i, j, k] = (b * wz[i, j, k] - c * wy[i, j, k]) * s; V[i, j, k] = (c * wx[i, j, k] - a * wz[i, j, k]) * s; W[i, j, k] = (a * wy[i, j, k] - b * wx[i, j, k]) * s
    for i in prange(3, nx - 2):
        for j in range(3, ny - 2):
            for k in range(3, nz - 2):
                u[i, j, k] += .5 * (U[i, j, k] + U[i - 1, j, k]); v[i, j, k] += .5 * (V[i, j, k] + V[i, j - 1, k]); w[i, j, k] += .5 * (W[i, j, k] + W[i, j, k - 1])

class Sim:
    def __init__(s, nx, ny, nz, dx, line=False):
        s.n = (nx, ny, nz); s.dx = dx; z = lambda *a: np.zeros(a, F)
        s.u = z(nx + 1, ny, nz); s.v = z(nx, ny + 1, nz); s.w = z(nx, ny, nz + 1); s.T = z(nx, ny, nz); s.S = z(nx, ny, nz); s.F = z(nx, ny, nz); s.div = z(nx, ny, nz)
        e = [2 - 2 * np.cos(np.pi * np.arange(n) / n) for n in s.n]; L = e[0][:, None, None] + e[1][None, :, None] + e[2][None, None, :]; L[0, 0, 0] = 1; s.iL = (-1 / L).astype(F); s.iL[0, 0, 0] = 0
        g = lambda n: np.clip(np.minimum(np.arange(n), n - 1 - np.arange(n)) / (.07 * n), 0, 1)
        top = np.clip((nz - 1 - np.arange(nz)) / (.10 * nz), 0, 1); s.damp = ((np.ones(nx) if line else g(nx))[:, None, None] * g(ny)[None, :, None] * top[None, None, :]).astype(F)
    def project(s, dt):
        d = (np.diff(s.u, axis=0) + np.diff(s.v, axis=1) + np.diff(s.w, axis=2)) / 1. - s.div * s.dx
        p = idctn(dctn(d, type=2, workers=NT, norm='ortho') * s.iL, type=2, workers=NT, norm='ortho', overwrite_x=True)
        s.u[1:-1] -= np.diff(p, axis=0); s.v[:, 1:-1] -= np.diff(p, axis=1); s.w[:, :, 1:-1] -= np.diff(p, axis=2)
        s.u[0] = s.u[-1] = 0; s.v[:, 0] = s.v[:, -1] = 0; s.w[:, :, 0] = s.w[:, :, -1] = 0
    def step(s, dt, buoy, eps, cool, burn, soot, expand, wind=0., weigh=0., lim=60.):
        h = dt / s.dx; u, v, w = s.u, s.v, s.w
        # burn: fuel needs air, so it goes fastest where it has mixed to a middling amount
        r = np.minimum(s.F, burn * dt * (.25 + s.F * np.exp(-1.3 * s.F) * 2.2) * (s.F > .002)); s.F -= r; s.T += r * 1.0; s.S += r * soot
        s.div = expand * r / dt
        s.T -= dt * cool * (.18 * s.T + .82 * np.maximum(s.T, 0) ** 3 / 1.6); np.maximum(s.T, 0, out=s.T)
        b = dt * (buoy * s.T - weigh * s.S); s.w[:, :, 1:-1] += .5 * (b[:, :, 1:] + b[:, :, :-1])
        confine(u, v, w, eps, dt * 1., lim)
        if wind: s.u[1:-1] += dt * wind * .5 * ((s.T + s.S)[1:] + (s.T + s.S)[:-1] > .02)
        s.project(dt)
        u, v, w = s.u, s.v, s.w
        nu = advect(u, u, v, w, h, (.5, 0, 0), .9); nv = advect(v, u, v, w, h, (0, .5, 0), .9); nw = advect(w, u, v, w, h, (0, 0, .5), .9)
        s.T = advect(s.T, u, v, w, h); s.S = advect(s.S, u, v, w, h); s.F = advect(s.F, u, v, w, h)
        s.u, s.v, s.w = nu, nv, nw; d = s.damp
        s.S *= .5 + .5 * d; s.T *= .5 + .5 * d; s.F *= .5 + .5 * d; s.u[1:-1] *= .5 * (d[1:] + d[:-1]) * .3 + .7; s.v[:, 1:-1] *= .5 * (d[:, 1:] + d[:, :-1]) * .3 + .7; s.w[:, :, 1:-1] *= .5 * (d[:, :, 1:] + d[:, :, :-1]) * .3 + .7
        s.project(dt)

@njit(parallel=True, fastmath=True)
def shade(sig, L, step):
    """transmittance to a light: L is the way to it, x-dominant and to the left"""
    nx, ny, nz = sig.shape; tau = np.zeros((nx, ny, nz), np.float32); dy = L[1] / -L[0]; dz = L[2] / -L[0]; dl = step / -L[0]
    for i in range(1, nx):
        for j in prange(ny):
            for k in range(nz):
                y = j + dy; z = k + dz
                if y < 0 or z < 0 or y > ny - 1.01 or z > nz - 1.01: tau[i, j, k] = 0.; continue
                J = int(y); K = int(z); a = y - J; b = z - K
                t = (tau[i - 1, J, K] * (1 - a) + tau[i - 1, J + 1, K] * a) * (1 - b) + (tau[i - 1, J, K + 1] * (1 - a) + tau[i - 1, J + 1, K + 1] * a) * b
                s = (sig[i - 1, J, K] * (1 - a) + sig[i - 1, J + 1, K] * a) * (1 - b) + (sig[i - 1, J, K + 1] * (1 - a) + sig[i - 1, J + 1, K + 1] * a) * b
                tau[i, j, k] = t + .5 * (s + sig[i, j, k]) * dl
    return tau

@njit(parallel=True, fastmath=True)
def march(sig, em, ill, U, W, x0, z0, wd, ht, N, step):
    """orthographic view along +y; x0, z0 lower corner and wd width of the frame, in cells"""
    nx, ny, nz = sig.shape; o = np.zeros((N, N, 5), np.float32)
    for r in prange(N):
        z = z0 + (N - 1 - r + .5) / N * ht - .5
        for c in range(N):
            x = x0 + (c + .5) / N * wd - .5
            if x < 0 or x > nx - 1.01 or z > nz - 1.01: continue
            z_ = max(z, 0.); i = int(x); k = int(z_); fx = x - i; fz = z_ - k; T = 1.; h = 0.; l = 0.; mu = 0.; mw = 0.
            w00 = (1 - fx) * (1 - fz); w01 = (1 - fx) * fz; w10 = fx * (1 - fz); w11 = fx * fz
            for j in range(ny):
                s = sig[i, j, k] * w00 + sig[i, j, k + 1] * w01 + sig[i + 1, j, k] * w10 + sig[i + 1, j, k + 1] * w11
                e = em[i, j, k] * w00 + em[i, j, k + 1] * w01 + em[i + 1, j, k] * w10 + em[i + 1, j, k + 1] * w11
                if s < 1e-4 and e < 1e-4: continue
                a = 1 - np.exp(-s * step); q = T * a
                h += T * e * step * (1 if s * step < .01 else a / (s * step))
                l += q * (ill[i, j, k] * w00 + ill[i, j, k + 1] * w01 + ill[i + 1, j, k] * w10 + ill[i + 1, j, k + 1] * w11); g = q + T * e * step * .2
                mu += g * U[i, j, k]; mw += g * W[i, j, k]; T *= 1 - a
                if T < .004: break
            A = 1 - T; o[r, c, 0] = h; o[r, c, 1] = l; o[r, c, 2] = A; o[r, c, 3] = mu; o[r, c, 4] = mw
    return o

def frame(s, crop, N, ks, ke, p=2.6, ss=2, asp=1., kf=0., edge=(.12, .34)):
    """crop: centre x, bottom z, width, in metres; asp: width over height; kf: how solid the flame itself is.
    A solid flame shows the folds of its near surface, a clear one only a blur of everything along the way."""
    dx = s.dx
    if kf: q = np.clip((s.T - edge[0]) / (edge[1] - edge[0]), 0, 1); q = q * q * (3 - 2 * q); sig = gaussian_filter(ks * s.S + kf * q, .45); em = gaussian_filter(kf * q * ke * np.maximum(s.T, 0) ** p, .45)
    else: sig = gaussian_filter(ks * s.S, .6); em = gaussian_filter(ke * np.maximum(s.T, 0) ** p, .6)
    v = np.array([-.72, -.40, .56]); v /= np.linalg.norm(v); t = shade(sig, v, dx); ill = np.exp(-t)
    ill = .80 * ill + .20 * np.exp(-.28 * t)  # light that has bounced around inside
    U = .5 * (s.u[1:] + s.u[:-1]); W = .5 * (s.w[:, :, 1:] + s.w[:, :, :-1]); cx, z0, wd = crop
    o = march(sig, em, ill.astype(F), U, W, (cx - wd / 2) / dx + s.n[0] / 2, z0 / dx, wd / dx, wd / asp / dx, N * ss, dx)
    o = o.reshape(N, ss, N, ss, 5).mean((1, 3)); a = np.maximum(o[..., 2], 1e-4); g = np.maximum(a, .02)
    return dict(heat=o[..., 0], light=o[..., 1] / a, alpha=o[..., 2], mx=o[..., 3] / (g + o[..., 0] * .2) / wd, my=o[..., 4] / (g + o[..., 0] * .2) / wd * asp)

def regrid(a, W, D, H, nc):
    """carry a sim over into a bigger box"""
    dx = W / nc; b = Sim(*[int(round(q / dx / 8)) * 8 for q in (W, D, H)], dx); k = dx / a.dx
    for f, off in (('u', (.5, 0, 0)), ('v', (0, .5, 0)), ('w', (0, 0, .5)), ('T', (0, 0, 0)), ('S', (0, 0, 0)), ('F', (0, 0, 0))):
        A = getattr(a, f); B = getattr(b, f); c = []
        for ax in range(3):
            i = np.arange(B.shape[ax]) - off[ax]; o = a.n[ax] / 2 - .5 if ax < 2 else -.5; p = b.n[ax] / 2 - .5 if ax < 2 else -.5; c.append((i - p) * k + o + off[ax])
        gather(gaussian_filter(A, max(0., (k * k - 1)) ** .5 * .35), *[q.astype(F) for q in c], B)
    return b

@njit(parallel=True, fastmath=True)
def gather(A, x, y, z, B):
    for i in prange(len(x)):
        for j in range(len(y)):
            for k in range(len(z)):
                if -.5 <= x[i] <= A.shape[0] - .5 and -.5 <= y[j] <= A.shape[1] - .5 and z[k] <= A.shape[2] - .5: B[i, j, k] = samp(A, x[i], y[j], z[k])

def noise(n, scale, rng):
    """band limited noise with unit spread, scale in cells"""
    m = [max(4, int(np.ceil(k / scale)) + 3) for k in n]; a = rng.standard_normal(m).astype(F)
    a = zoom(a, [(k + scale * 2) / q for k, q in zip(n, m)], order=3)[:n[0], :n[1], :n[2]]; return (a - a.mean()) / a.std()

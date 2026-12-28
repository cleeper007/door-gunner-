"""Shared by the bakers here: noise, cells and light that wrap round, so a picture can be laid edge to edge."""
import numpy as np
from scipy import ndimage as nd
from scipy.special import erf

def rng(s): return np.random.default_rng(s)
def smooth(a, b, v): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return a + (b - a) * (t[..., None] if np.ndim(t) == 2 and (np.ndim(a) == 3 or np.ndim(b) in (1, 3)) else t)
def lin(c): c = np.asarray(c, float); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)

def noise(n, fx, fy, seed, oct=5, fall=.5):
    """cloudy noise, 0 to 1, evenly spread. fx and fy are how many blobs fit across and down"""
    k = np.fft.fftfreq(n) * n; X, Y = np.meshgrid(k, k); out = np.zeros((n, n)); r = rng(seed)
    for o in range(oct):
        d = np.hypot(X / (fx * 2 ** o), Y / (fy * 2 ** o)); f = np.fft.ifft2(np.fft.fft2(r.standard_normal((n, n))) * np.exp(-((d - .6) / .38) ** 2)).real; out += f / f.std() * fall ** o
    return .5 + .5 * erf(out / out.std() / 2 ** .5)

def warp(a, dx, dy, order=1):
    n = a.shape[0]; y, x = np.mgrid[:n, :n].astype(float); return nd.map_coordinates(a, [y + dy, x + dx], order=order, mode='grid-wrap')

def cells(n, nx, ny, seed, dx=0, dy=0, jit=.9):
    """broken slabs. Gives the number of the slab at every point, how far it is to the nearest crack (0 on the crack), and the way to the middle"""
    r = rng(seed); y, x = np.mgrid[:n, :n].astype(float); u = (x + dx) / n * nx; v = (y + dy) / n * ny; jx = r.random((ny, nx)) * jit + (1 - jit) / 2; jy = r.random((ny, nx)) * jit + (1 - jit) / 2
    iu, iv = np.floor(u).astype(int), np.floor(v).astype(int); B = np.full((n, n), 1e9); S = B.copy(); I = np.zeros((n, n), int); PX = np.zeros((n, n)); PY = PX.copy()
    for a in (-2, -1, 0, 1, 2):
        for b in (-2, -1, 0, 1, 2):
            cx, cy = iu + a, iv + b; mx, my = cx % nx, cy % ny; px, py = cx + jx[my, mx] - u, cy + jy[my, mx] - v; d = np.hypot(px, py); m = d < B; S = np.where(m, B, np.minimum(S, d)); B = np.where(m, d, B); I = np.where(m, my * nx + mx, I); PX = np.where(m, px, PX); PY = np.where(m, py, PY)
    return I, S - B, PX, PY

def blur(a, s): return nd.gaussian_filter(a, s, mode='wrap')
def slope(h, texel):
    """which way a height map leans, across and up the picture"""
    return (np.roll(h, 1, 1) - np.roll(h, -1, 1)) / (2 * texel), (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * texel)
def hollow(h, texel, sizes):
    """how open each point is to the sky, 1 on a crest and falling in a hollow: the height set against its own blur, small and large"""
    o = np.ones_like(h)
    for s in sizes: d = (blur(h, s / texel) - h) / s; o *= 1 / (1 + np.maximum(d, 0) * 2.2) * (1 + np.clip(-d, 0, .5) * .25)
    return np.clip(o, 0, 1.15)
def half(a):
    n = a.shape[0] // 2; return a.reshape(n, 2, n, 2, *a.shape[2:]).mean((1, 3))
def packn(nx, ny, b):
    l = 1 / np.sqrt(nx * nx + ny * ny + 1); return np.dstack([nx * l * .5 + .5, ny * l * .5 + .5, np.clip(b, 0, 1)])

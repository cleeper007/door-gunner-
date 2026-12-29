"""python3 flash.py <tex dir>
Our own muzzle flash, 1024 x 1024: two stars seen end on (top) and two tongues of flame seen from the side (bottom, muzzle at the left).
White at the heart, then yellow, orange and a red ragged fringe. Drawn added on to the picture, so black is nothing."""
import sys, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

N = 512
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))

def noise(rng, cell, tall=None):  # smooth lumps, cell pixels wide and tall pixels high
    def axis(c): i = np.arange(N) / c; k = i.astype(int); f = i - k; return k, f * f * (3 - 2 * f)
    (k, f), (m, e) = axis(cell), axis(tall or cell); g = rng.random((m[-1] + 2, k[-1] + 2))
    a = g[m][:, k] * (1 - f) + g[m][:, k + 1] * f; b = g[m + 1][:, k] * (1 - f) + g[m + 1][:, k + 1] * f
    return a * (1 - e[:, None]) + b * e[:, None]

def colour(h):  # heat to colour: the hotter, the whiter
    stops = [0, .06, .22, .45, .72, 1.0]; rgb = [(0, 0, 0), (.20, .035, .0), (.62, .20, .02), (.98, .50, .09), (1., .84, .42), (1., 1., 1.)]
    return np.stack([np.interp(h, stops, [c[i] for c in rgb]) for i in range(3)], -1)

def petal(u, v, ang, length, width, fork, wob):
    """one tongue from the middle outwards, splitting in two towards its end"""
    a = u * np.cos(ang) + v * np.sin(ang); b = -u * np.sin(ang) + v * np.cos(ang) + wob * np.clip(u * u + v * v, 0, 1) ** .5
    t = np.clip(a / length, 0, 1); split = fork * ss(.4, 1., t); half = width * (1 - t) ** .7 * (.55 + .9 * ss(0, .3, t)) + .004
    d = np.minimum(np.abs(b - split), np.abs(b + split)) / half
    return np.exp(-d * d * 1.4) * ss(0, .06, a) * (1 - ss(.75, 1.02, a / length)) * (1 - .72 * t)

def star(seed):
    rng = np.random.default_rng(seed); x = (np.arange(N) + .5) / N * 2 - 1; u, v = np.meshgrid(x, x)
    wu = u + (noise(rng, 40) - .5) * .11 + (noise(rng, 17) - .5) * .045; wv = v + (noise(rng, 40) - .5) * .11 + (noise(rng, 17) - .5) * .045
    h = np.zeros_like(u); n = 5; a0 = rng.uniform(0, 6.28)
    for i in range(n): h = np.maximum(h, petal(wu, wv, a0 + i * 6.283 / n + rng.uniform(-.28, .28), rng.uniform(.62, .96), rng.uniform(.075, .125), rng.uniform(.05, .1), rng.uniform(-.07, .07)) * rng.uniform(.75, 1.))
    for i in range(7): h = np.maximum(h, petal(wu, wv, rng.uniform(0, 6.28), rng.uniform(.3, .6), rng.uniform(.022, .045), 0, 0) * rng.uniform(.5, .85))
    r = np.hypot(wu, wv); h = h * (.62 + .76 * noise(rng, 11)) + np.exp(-r * r * 34) * 1.15 + np.exp(-r * r * 7) * .20
    h *= 1 - .34 * np.exp(-np.hypot(u, v) ** 2 * 420)  # the mouth of the barrel shows as a darker spot in the glare
    return np.clip(h, 0, 1) * (1 - ss(.86, .99, np.hypot(u, v)))

def side(seed):
    rng = np.random.default_rng(seed); x = (np.arange(N) + .5) / N; u, v = np.meshgrid(x, x * 2 - 1)
    wu = u + (noise(rng, 40) - .5) * .07; wv = v + (noise(rng, 60, 26) - .5) * .24 + (noise(rng, 30, 13) - .5) * .09
    h = np.zeros_like(u); x0 = .06
    def tongue(ang, length, width, fork, amp):
        return petal((wu - x0) * 2, wv * .8, ang, length, width, fork, rng.uniform(-.06, .06)) * amp
    h = np.maximum(h, tongue(rng.uniform(-.05, .05), 1.8, .2, .07, 1.))
    for s in (-1, 1): h = np.maximum(h, tongue(s * rng.uniform(.55, .9), rng.uniform(.55, .85), .1, .05, rng.uniform(.6, .85)))
    for i in range(3): h = np.maximum(h, tongue(rng.uniform(-.35, .35), rng.uniform(.8, 1.6), .05, 0, rng.uniform(.5, .8)))
    d = ((wu - .14) / .1) ** 2 + (wv / .26) ** 2; h = h * (.55 + .9 * noise(rng, 58, 13)) + np.exp(-d) * 1.1
    return np.clip(h, 0, 1) * ss(.01, .06, u) * (1 - ss(.9, .995, u)) * (1 - ss(.82, .99, np.abs(v)))

o = np.zeros((2 * N, 2 * N, 3))
for i, h in enumerate((star(12), star(31), side(5), side(23))):
    o[i // 2 * N:(i // 2 + 1) * N, i % 2 * N:(i % 2 + 1) * N] = colour(gaussian_filter(h, 1.6))
Image.fromarray(np.clip(o * 255 + .5, 0, 255).astype(np.uint8)).save(sys.argv[1] + '/flash.webp', quality=88, method=6)

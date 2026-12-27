"""python3 pack.py <grown dir> <tex in> <tex out> <fol.json>   puts the grown cards and the two barks into the foliage atlas"""
import sys, os, json, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
Image.MAX_IMAGE_PIXELS = None; import cv2
src, ti, to, js = sys.argv[1:5]; W, H = 4096, 2048
L = lambda f, m: np.asarray(Image.open(f).convert(m)).astype(np.float32)
C, A, N = L(ti + '/fol_c.webp', 'RGB').copy(), L(ti + '/fol_a.webp', 'L').copy(), L(ti + '/fol_n.webp', 'RGB').copy(); UV = json.load(open(js))
srgb = lambda x: np.where(x < .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-6) ** (1 / 2.4) - .055) * 255
def fill(c, a):  # push colour outward so the small mip levels never pull in background
    p, w = c * a[..., None], a.copy(); lv = [(p, w)]
    while min(lv[-1][1].shape) > 1: q, v = lv[-1]; h, k = q.shape[0] // 2, q.shape[1] // 2; lv.append((q.reshape(h, 2, k, 2, 3).mean((1, 3)), v.reshape(h, 2, k, 2).mean((1, 3))))
    acc = np.broadcast_to(lv[-1][0].sum((0, 1)) / max(lv[-1][1].sum(), 1e-4), lv[-1][0].shape)
    for q, v in lv[-2::-1]: acc = acc.repeat(2, 0).repeat(2, 1); k = np.clip(v * 8, 0, 1)[..., None]; acc = q / np.maximum(v, 1e-4)[..., None] * k + acc * (1 - k)
    return acc
def cell(name, x, y, w, h, crop=1.):
    """x, y: top left in the 4096x2048 sheet; crop keeps the lower part of the card"""
    if not os.path.exists(f'{src}/{name}_c.png'): return
    c, n = [cv2.cvtColor(cv2.imread(f'{src}/{name}_{k}.png', -1), cv2.COLOR_BGRA2RGBA).astype(np.float32) / 65535 for k in 'cn']; r = int(c.shape[0] * crop); c, n = c[-r:], n[-r:]; s = r // h
    f = lambda q: q.reshape(h, s, w, c.shape[1] // w, -1).mean((1, 3)); a = f(c[..., 3:])[..., 0]; al = np.maximum(a, 1e-4)[..., None]; col = f(c[..., :3] * c[..., 3:]) / al; nn = f(n[..., :3] * n[..., 3:]) / al
    # keep some of the crispness that shrinking takes away
    b = np.stack([gaussian_filter(col[..., i] * a, 1.1) for i in range(3)], -1) / np.maximum(gaussian_filter(a, 1.1), 1e-3)[..., None]; col = np.clip(col + (col - b) * .35, .3 * col, 2.5 * col)
    s_ = np.s_[y:y + h, x:x + w]; C[s_] = srgb(fill(col, a)); A[s_] = a * 255; N[s_] = fill(nn, a) * 255; m = 6 / 4096; UV[name] = [round(x / W + m / 4, 5), round(1 - (y + h) / H + (0 if name.startswith('hya') else m / 2), 5), round((x + w) / W - m / 4, 5), round(1 - y / H - m / 2, 5)]; print(name, 'cover %.2f' % (a > .42).mean())
for i, k in enumerate(['sprA-1', 'sprA-2', 'sprB-1', 'sprB-2', 'sprC-1', 'sprC-2', 'sprD-1', 'sprD-2']): cell(k, i * 512, 0, 512, 512)
cell('frond', 0, 512, 512, 1024); cell('banana', 1024, 1536, 256, 512); cell('nipa', 512, 512, 512, 1024)
cell('hya-1', 2048, 1536, 512, 256, .5); cell('hya-2', 2048, 1792, 512, 256, .5); cell('frondd', 3584, 1536, 256, 512)
# barks: tile sideways, mirrored up the trunk
rng = np.random.default_rng(5)
def noise(fx, fy, s=512):
    f = np.fft.rfft2(rng.standard_normal((s, s))); ky = np.abs(np.fft.fftfreq(s) * s)[:, None]; kx = (np.fft.rfftfreq(s) * s)[None]; q = np.fft.irfft2(f * np.exp(-((kx / fx) ** 2 + (ky / fy) ** 2)), s=(s, s)); return q / q.std()
def bark(x, y, col, hgt, bump):
    gx = np.roll(hgt, -1, 1) - np.roll(hgt, 1, 1); gy = np.roll(hgt, -1, 0) - np.roll(hgt, 1, 0); n = np.stack([-gx * bump, gy * bump, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); s_ = np.s_[y:y + 512, x:x + 512]; C[s_] = srgb(np.clip(col, 0, 1)); A[s_] = 255; N[s_] = n * 127.5 + 127.5
r = noise(46, 7) + .6 * noise(96, 14) + .35 * noise(150, 60); fis = np.clip((r + 1.5) / 2.4, 0, 1); fis = fis * fis * (3 - 2 * fis); tone = 1 + .11 * noise(4, 3) + .08 * noise(110, 30); lic = np.clip(noise(7, 6) * .7 + noise(34, 34) * .4 - 1.0, 0, 1)
b = (np.array([.082, .070, .056]) + fis[..., None] * np.array([.098, .090, .078])) * tone[..., None]; b = b * (1 - lic[..., None] * .45) + np.array([.165, .172, .145]) * lic[..., None] * .45; bark(1536, 1536, b, fis * .8 + r * .08, 2.6)
yy = np.arange(512)[:, None] / 512; wob = .013 * noise(3, 2) + .006 * noise(9, 5) + .002 * noise(26, 9); ph = (yy + wob) * 13 % 1; ring = (np.exp(-(ph / .10) ** 2) + np.exp(-((1 - ph) / .045) ** 2)) * np.clip(.62 + .30 * noise(5, 13), .15, 1);  # old leaf scars: uneven, never a drawn line right round
st = noise(50, 4) * .5 + noise(110, 20) * .5; tone = 1 + .10 * noise(4, 3) + .13 * st + .10 * np.sin(np.floor((yy + wob) * 13) * 2.7)
crack = np.clip(noise(60, 9) - 1.7, 0, 1); b = np.array([.205, .188, .160]) * (tone * (1 - .46 * np.clip(ring, 0, 1)) * (1 - .4 * crack))[..., None]; bark(3072, 1536, b, -ring * .7 - crack * .25 + st * .14, 2.0); UV['PALM'] = [3074 / W, 2 / H, 3582 / W, 510 / H]
S = lambda x, m, f, q: Image.fromarray(np.clip(x + .5, 0, 255).astype(np.uint8), m).save(to + f, quality=q, method=6)
S(C, 'RGB', '/fol_c.webp', 88); S(A, 'L', '/fol_a.webp', 88); S(N, 'RGB', '/fol_n.webp', 86); json.dump(UV, open(js, 'w'))

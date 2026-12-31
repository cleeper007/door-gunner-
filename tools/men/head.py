"""The soldiers' head, sculpted: a solid described by distances (skull, brow, nose, lips, ears, neck, hair), wrapped by a net of points that is finest over the face. Used by body.py.
The eyes, brows and hairline are drawn by DRESS in js/men.js, so moving a feature here means moving it there too."""
import numpy as np
C = np.array([0, 1.55, 0])          # everything below is measured from here: x to his left, y up, z forward
L = lambda p: np.sqrt((p * p).sum(-1))
def ball(p, c, r): return L(p - np.array(c)) - r
def egg(p, c, r, tilt=0):
    q = p - np.array(c); r = np.array(r)
    if tilt: s, k = np.sin(tilt), np.cos(tilt); q = np.stack([q[..., 0], k * q[..., 1] + s * q[..., 2], k * q[..., 2] - s * q[..., 1]], -1)
    a = L(q / r); return a * (a - 1) / np.maximum(L(q / (r * r)), 1e-6)
def rod(p, a, b, r0, r1=None):
    a, b = np.array(a), np.array(b); r1 = r0 if r1 is None else r1; t = np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1); return L(p - a - t[..., None] * (b - a)) - (r0 + (r1 - r0) * t)
def add(a, b, k): h = np.maximum(k - abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k / 4
def cut(a, b, k): return -add(-a, b, k)
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def hairline(p):    # how far above the edge of the hair a point is. The same sum is in DRESS
    a = np.arctan2(abs(p[..., 0]), p[..., 2] + .012)
    e = .070 - .012 * ss(.35, .75, a) - .062 * ss(.86, 1.12, a) + .032 * ss(1.24, 1.42, a) - .082 * ss(1.85, 2.25, a); return p[..., 1] - e
def head(p):
    p = np.stack([abs(p[..., 0]), p[..., 1], p[..., 2]], -1)
    d = egg(p, (0, .034, -.018), (.072, .083, .087))
    d = add(d, egg(p, (0, .046, .020), (.056, .044, .054)), .03)
    d = add(d, egg(p, (0, -.014, .020), (.055, .062, .056)), .03)
    d = add(d, egg(p, (0, -.050, .028), (.043, .030, .044)), .03)
    d = add(d, rod(p, (.047, -.040, -.004), (.016, -.074, .060), .015, .012), .024)
    d = add(d, egg(p, (0, -.073, .071), (.017, .014, .014)), .016)
    d = add(d, egg(p, (.041, -.009, .047), (.021, .016, .021)), .024)
    d = cut(d, egg(p, (.0675, -.038, .046), (.012, .022, .024)), .014)
    d = add(d, egg(p, (0, -.050, .066), (.027, .022, .020)), .016)
    d = add(d, rod(p, (.010, .035, .073), (.044, .033, .058), .0085, .007), .014)
    d = cut(d, egg(p, (.030, .014, .087), (.018, .0105, .016)), .014)
    d = add(d, egg(p, (.031, .0155, .0575), (.0165, .0125, .0160)), .004)
    d = add(d, rod(p, (0, .022, .0705), (0, -.017, .0885), .0064, .0082), .014)
    d = add(d, ball(p, (0, -.0220, .0915), .0102), .009)
    d = add(d, egg(p, (.0134, -.0255, .0825), (.0072, .0070, .0092)), .005)
    d = cut(d, egg(p, (.0070, -.0345, .0880), (.0038, .0040, .0055)), .003)
    d = cut(d, rod(p, (.019, -.025, .0865), (.031, -.050, .0785), .0008), .009)
    d = add(d, rod(p, (.0045, -.0470, .0855), (.0200, -.0520, .0755), .0046, .0026), .005)
    d = add(d, rod(p, (0, -.0575, .0835), (.0170, -.0545, .0755), .0054, .0030), .005)
    d = cut(d, rod(p, (0, -.0520, .0915), (.0230, -.0530, .0800), .0014), .003)
    d = cut(d, egg(p, (0, -.0665, .0900), (.016, .0035, .006)), .008)
    n = rod(p, (0, -.19, -.026), (0, -.03, -.016), .052, .050); n = add(n, rod(p, (.046, -.030, -.022), (.012, -.150, .024), .010), .016); n = add(n, ball(p, (0, -.104, .030), .009), .014); d = add(d, n, .022)
    e = egg(p, (.0790, .002, -.012), (.0085, .0315, .0185), -.18); e = cut(e, egg(p, (.0890, .003, -.006), (.0075, .0190, .0095), -.18), .004); d = add(d, e, .006)
    h = hairline(p); m = ss(-.001, .011, h) * ss(.0855, .0780, p[..., 0]); th = np.arctan2(p[..., 0], p[..., 2])
    return d - m * (.0062 + .0016 * np.sin(th * 19 + p[..., 1] * 60) * np.sin(p[..., 1] * 150 + th * 7) + .0035 * ss(.05, .11, p[..., 1]))
# the net: rays from the middle of the head, close together over the face
def spread(f, n):
    t = np.linspace(0, 1, 4001); w = f(t); c = np.r_[0, np.cumsum((w[1:] + w[:-1]) / 2)]; return np.interp(np.linspace(0, c[-1], n), c, t)
NU, NV = 27, 41                       # across one half, and top to bottom
u = spread(lambda t: 1 + 2.6 * np.exp(-(t / .24) ** 2) + 1.0 * np.exp(-((t - .56) / .07) ** 2), NU + 1) * np.pi
v = spread(lambda t: .8 + 2.6 * np.exp(-((t - .60) / .17) ** 2), NV)
a = np.r_[-u[::-1][:-1], u]           # closed at the back
end = -np.arctan2(.150, .046)
A, B = np.meshgrid(a, np.pi / 2 + v * (end - np.pi / 2)); D = np.stack([np.cos(B) * np.sin(A), np.sin(B), np.cos(B) * np.cos(A)], -1)
r = np.full(A.shape, .22)
for _ in range(260): r = r - np.clip(head(D * r[..., None]) * .55, -.01, .01)
P = D * r[..., None]; print('left over', abs(head(P)).max().round(5))
def grad(p, e=.0012): return np.stack([head(p + np.eye(3)[i] * e) - head(p - np.eye(3)[i] * e) for i in range(3)], -1)
N = grad(P); N /= L(N)[..., None]
occ = sum(np.clip(h - head(P + N * h), 0, None) * w for h, w in ((.004, 60), (.010, 34), (.022, 16), (.045, 6))); ao = np.clip(1 - occ, .25, 1)
R, W = P.shape[:2]; i = np.arange(R * W).reshape(R, W); q = [i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]]; F = np.concatenate([np.stack([q[0], q[1], q[2]], -1).reshape(-1, 3), np.stack([q[0], q[2], q[3]], -1).reshape(-1, 3)])
P, N, ao = P.reshape(-1, 3), N.reshape(-1, 3), ao.ravel(); F = F[L(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])) > 1e-9]
if np.einsum('ij,ij->', np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]), N[F[:, 0]]) < 0: F = F[:, ::-1]
P = P + C

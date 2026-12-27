"""Looks at leaf cards, before or after packing. The purple shows where a card is cut out.

     python see.py OUT.png GROWN frond banana          cards straight from grow.py, side by side
     python see.py OUT.png ../../tex ../../models/fol.json frond banana     the same cards out of the packed picture the game loads
     python see.py OUT.png GROWN --normals frond        the bumps instead of the colour

   For a quick look while shaping a leaf, grow it small: grow.py OUT 512 10 frond   (ten seconds a card, against a minute or more at 1024 40)
   Prints how much of each card is leaf. Under about .25 and the plant will look thin, over .75 and it will look like a paddle."""
import json, os, sys, cv2, numpy as np
a = [x for x in sys.argv[1:] if x != '--normals']; nor = '--normals' in sys.argv; out, d, *names = a; kind = 'n' if nor else 'c'; T = []
if names[0].endswith('.json'):
    uv = json.load(open(names.pop(0))); uv = uv.get('uv', uv); C = cv2.imread(os.path.join(d, f'fol_{kind}.webp'), -1).astype(float) / 255; A = cv2.imread(os.path.join(d, 'fol_a.webp'), -1).astype(float) / 255; A = A if A.ndim == 2 else A[..., 0]
    A = cv2.resize(A, (C.shape[1], C.shape[0])); H, W = A.shape
    for n in names:
        x0, y0, x1, y1 = uv[n][:4]; y0, y1 = sorted((1 - y0, 1 - y1)); s = np.s_[int(y0 * H):int(y1 * H), int(min(x0, x1) * W):int(max(x0, x1) * W)]; T.append((n, C[s][..., :3], A[s][..., None]))
else:
    for n in names:
        c = cv2.imread(os.path.join(d, n + '_c.png'), -1).astype(float); c /= 65535 if c.max() > 255 else 255; al = c[..., 3:]
        if nor: q = cv2.imread(os.path.join(d, n + '_n.png'), -1).astype(float); rgb = q[..., :3] / (65535 if q.max() > 255 else 255)
        else: rgb = np.clip(c[..., :3], 0, 1) ** (1 / 2.2)
        T.append((n, rgb, al))
h = max(t[1].shape[0] for t in T); row = []
for n, c, al in T:
    p = c * al + np.array([.45, .25, .45]) * (1 - al); k = h / p.shape[0]; p = (cv2.resize(p, (max(1, int(p.shape[1] * k)), h)) * 255).clip(0, 255).astype(np.uint8).copy(); cv2.putText(p, n, (8, 26), cv2.FONT_HERSHEY_SIMPLEX, .8, (0, 255, 255), 2); row.append(p); print(f'{n}: {(al > .42).mean():.2f} of the card is leaf')
cv2.imwrite(out, np.concatenate(row, 1))

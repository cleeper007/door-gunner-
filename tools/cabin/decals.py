# Everything printed, painted or pinned up in the cabin, on one sheet: tex/cb_decal.webp, and where each piece sits: decals.json (used by build.py)
# Run: python3 decals.py ../../tex/cb_decal.webp
import json, math, random, sys, io, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 2048, 1792; S = Image.new('RGB', (W, H), (40, 42, 38)); where = {}; R = random.Random(1968); here = os.path.dirname(os.path.abspath(__file__))
def woff(name):
    from fontTools.ttLib import TTFont
    f = TTFont(f'{here}/../../fonts/{name}.woff2'); f.flavor = None; b = io.BytesIO(); f.save(b); return b.getvalue()
FT = {'st': woff('tailboom'), 'pen': woff('pencil'), 'ty': woff('courier'), 'n': woff('franklin')}; L = '/usr/share/fonts/truetype/liberation/Liberation'
def font(k, s): return ImageFont.truetype(io.BytesIO(FT[k]) if k in FT else L + {'b': 'Sans-Bold', 's': 'Serif-Bold', 'si': 'Serif-BoldItalic'}[k] + '.ttf', s)
todo = []
def put(name, im): todo.append((name, im))
def pack():
    """shelves, tallest first, each piece with a border of repeated pixels"""
    x = y = row = 0
    for name, im in sorted(todo, key=lambda t: -t[1].height):
        w, h = im.size
        if x + w + 8 > W: x, y, row = 0, y + row, 0
        assert y + h + 8 <= H, 'sheet is full at ' + name
        S.paste(im.resize((w + 8, h + 8)), (x, y)); S.paste(im, (x + 4, y + 4)); where[name] = [(x + 4) / W, 1 - (y + 4 + h) / H, (x + 4 + w) / W, 1 - (y + 4) / H, w / h]; x += w + 8; row = max(row, h + 8)
    return y + row
def new(w, h, c): return Image.new('RGB', (w, h), c)
def text(d, xy, s, k, size, c, a='mm', **o): d.text(xy, s, font=font(k, size), fill=c, anchor=a, stroke_width=1 if k == 'n' and size > 15 else 0, stroke_fill=c, **o)
def grain(im, k=10, spots=0, dark=.5, seed=1):
    a = np.asarray(im).astype(float); r = np.random.default_rng(seed); a += r.normal(0, k, a.shape[:2])[..., None]
    if spots:
        m = Image.new('L', im.size); d = ImageDraw.Draw(m)
        for _ in range(spots): x, y, q = r.random() * im.width, r.random() * im.height, r.random() ** 2 * min(im.size) * .06 + .7; d.ellipse([x - q, y - q, x + q, y + q], fill=int(r.uniform(60, 230)))
        m = np.asarray(m.filter(ImageFilter.GaussianBlur(.8))) / 255.; a *= (1 - dark * m)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

# ---------- the instrument panel: 1024 x 372 for 1.44 x 0.52 m ----------
WH = (226, 224, 206)
def gauge(d, x, y, r, kind, a=0):
    d.ellipse([x - r - 5, y - r - 5, x + r + 5, y + r + 5], fill=(18, 18, 18), outline=(62, 63, 60), width=3); d.ellipse([x - r, y - r, x + r, y + r], fill=(5, 6, 6))
    P = lambda t, q: (x + math.sin(t) * r * q, y - math.cos(t) * r * q)
    if kind == 'horizon':
        m = Image.new('L', (int(2 * r), int(2 * r))); ImageDraw.Draw(m).ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=255); f = new(int(4 * r), int(4 * r), (22, 24, 26)); fd = ImageDraw.Draw(f); fd.rectangle([0, 0, 4 * r, 2 * r + 3], fill=(112, 126, 134)); fd.line([0, 2 * r + 3, 4 * r, 2 * r + 3], fill=WH, width=3)
        for i in (-2, -1, 1, 2): fd.line([2 * r - r * .3, 2 * r + 3 + i * r * .26, 2 * r + r * .3, 2 * r + 3 + i * r * .26], fill=WH, width=2)
        f = f.rotate(9, Image.BICUBIC).crop((int(r), int(r), int(3 * r), int(3 * r))); d._image.paste(f, (int(x - r), int(y - r)), m); d.line([x - r * .62, y, x - r * .2, y], fill=(235, 190, 70), width=4); d.line([x + r * .2, y, x + r * .62, y], fill=(235, 190, 70), width=4); d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(235, 190, 70)); return
    n = {'big': 40, 'alt': 50, 'small': 20, 'comp': 36}[kind]
    for i in range(n):
        t = i / n * 2 * math.pi; major = i % (5 if n != 36 else 3) == 0
        if kind in ('big', 'small') and 2.35 < t < 3.95 and kind == 'small': continue
        d.line([P(t, .97), P(t, .80 if major else .89)], fill=WH, width=2 if major and r > 20 else 1)
    if r > 24:
        for i in range(n // (5 if n != 36 else 9)): t = i / (n // (5 if n != 36 else 9)) * 2 * math.pi; text(d, P(t, .62), {'comp': 'NESW'}.get(kind, '0123456789')[i % (4 if kind == 'comp' else 10)], 'n', int(r * .30), WH)
    if kind == 'big': d.arc([x - r * .93, y - r * .93, x + r * .93, y + r * .93], -60, 40, fill=(60, 140, 60), width=4); d.arc([x - r * .93, y - r * .93, x + r * .93, y + r * .93], 40, 52, fill=(190, 40, 26), width=5)
    if kind == 'small': d.arc([x - r * .9, y - r * .9, x + r * .9, y + r * .9], -120, 0, fill=(60, 140, 60), width=3); d.arc([x - r * .9, y - r * .9, x + r * .9, y + r * .9], 0, 14, fill=(190, 40, 26), width=3)
    if kind == 'comp': d.polygon([P(a, .55), P(a + 2.7, .3), P(a - 2.7, .3)], fill=(225, 170, 50))
    else: d.polygon([P(a, .84), P(a + 1.45, .07), P(a - 1.45, .07)], fill=(240, 238, 224)); 
    if kind == 'alt': d.polygon([P(2.2, .5), P(2.2 + 1.3, .08), P(2.2 - 1.3, .08)], fill=(240, 238, 224))
    q = r * .11; d.ellipse([x - q, y - q, x + q, y + q], fill=(30, 30, 30))
p = new(1024, 372, (24, 25, 24)); d = ImageDraw.Draw(p)
for side in (0, 1):
    ox = 28 if side == 0 else 610
    for i, (k, a) in enumerate([('big', .9), ('horizon', 0), ('alt', 5.6), ('big', 2.4), ('comp', .7), ('big', 4.7)]): gauge(d, ox + 56 + (i % 3) * 126, 92 + (i // 3) * 128, 50, k, a + side * .4)
    text(d, (ox + 182, 24), ['CAUTION  DO NOT EXCEED 124 KNOTS', 'AIRCRAFT  66-16927'][side], 'n', 15, (190, 188, 172))
for i in range(12): gauge(d, 440 + (i % 3) * 58, 58 + (i // 3) * 62, 22, 'small', R.uniform(-1.6, 1.1))
for i in range(20): cx, cy = 412 + (i % 5) * 42, 302 + (i // 5) * 16; lit = i == 11; d.rectangle([cx, cy, cx + 38, cy + 12], fill=(200, 112, 22) if lit else (44, 34, 18)); text(d, (cx + 19, cy + 6), ['ENG OIL', 'ENG ICE', 'ENG CHIP', 'L FUEL', 'R FUEL', 'FILTER', 'XMSN OIL', 'XMSN HOT', 'HYD', 'GOV', 'DC GEN', 'HEATER', 'INVTR', 'EXT PWR', 'CHIP', 'IFF', 'AUX', 'SPARE', 'SPARE', 'SPARE'][i], 'n', 9, (20, 14, 8) if lit else (140, 118, 74))
for ox in (28, 610):
    for i in range(9): x = ox + 20 + i * 42; d.ellipse([x - 9, 300, x + 9, 318], fill=(12, 12, 12), outline=(70, 70, 68)); d.rectangle([x - 2, 296, x + 2, 311], fill=(150, 150, 145)); text(d, (x, 330), ['VOL', 'HDG', 'NAV', 'MAIN', 'STBY', 'SYNC', 'LTS', 'FUEL', 'GOV'][i], 'n', 11, (180, 178, 164))
for x, y in [(12, 12), (1012, 12), (12, 360), (1012, 360), (400, 12), (624, 12), (400, 360), (624, 360)]: d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(74, 75, 72)); d.line([x - 4, y - 3, x + 4, y + 3], fill=(20, 20, 20), width=2)
put('panel', grain(p, 3))

# ---------- overhead switches, 380 x 620, and the radios on the pedestal, 300 x 620 ----------
def switches(w, h, rows):
    q = new(w, h, (30, 31, 29)); d = ImageDraw.Draw(q); y = 8
    for hh, n, kind, title in rows:
        d.rectangle([8, y, w - 8, y + hh - 6], fill=(20, 21, 20), outline=(68, 69, 65), width=2); text(d, (w / 2, y + 12), title, 'n', 14, (205, 202, 184))
        for i in range(n):
            x = 8 + (w - 16) * (i + .5) / n; c = y + hh * .60
            if kind == 't': d.ellipse([x - 10, c - 10, x + 10, c + 10], fill=(80, 81, 78)); up = R.random() < .65; nm = {'EXT LTS': ['POS', 'NAV', 'LDG', 'SRCH', 'BCN'], 'INVTR  MAIN GEN': ['MAIN', 'SPARE', 'GEN', 'BAT', 'BUS'], 'ENGINE': ['START', 'PUMP', 'PUMP', 'ICE', 'PITOT', 'GOV']}.get(title, ['HYD', 'TRIM', 'GOV', 'CHIP', 'LTS']); d.line([x, c, x, c + (-19 if up else 19)], fill=(206, 206, 200), width=7); text(d, (x, y + 29), nm[i % len(nm)], 'n', 11, (180, 178, 164))
            if kind == 'k': d.ellipse([x - 21, c - 17, x + 21, c + 25], fill=(9, 9, 9), outline=(76, 76, 72), width=2); a = R.uniform(-1, 1); d.line([x, c + 4, x + 18 * math.sin(a), c + 4 - 18 * math.cos(a)], fill=(228, 226, 210), width=4)
            if kind == 'b': d.ellipse([x - 8, c - 8, x + 8, c + 8], fill=(12, 12, 12), outline=(110, 110, 104), width=2); d.ellipse([x - 4, c - 4, x + 4, c + 4], fill=(150, 150, 142)); text(d, (x, c + 15), R.choice('5 10 15 20 35'.split()), 'n', 10, (176, 174, 160))
            if kind == 'f': d.rectangle([x - 30, c - 14, x + 30, c + 14], fill=(4, 5, 4), outline=(90, 90, 84)); text(d, (x, c), R.choice(['243.0', '121.5', '38.60', '251.8']), 'ty', 20, (232, 205, 130))
        y += hh
    return grain(q, 3)
put('overhead', switches(380, 620, [(86, 5, 't', 'EXT LTS'), (86, 4, 'k', 'CABIN HEAT  WIPERS'), (66, 9, 'b', 'AC CIRCUIT BREAKERS'), (66, 9, 'b', 'DC CIRCUIT BREAKERS'), (66, 9, 'b', 'DC CIRCUIT BREAKERS'), (86, 5, 't', 'INVTR  MAIN GEN'), (84, 4, 'k', 'INST LTG'), (70, 6, 't', 'ENGINE')]))
put('radios', switches(300, 620, [(110, 2, 'f', 'UHF COMMAND'), (70, 4, 'k', 'VOL'), (100, 2, 'f', 'FM HOMING'), (70, 4, 'k', 'SQUELCH'), (100, 2, 'f', 'VHF NAV'), (80, 5, 't', 'HYD  FORCE TRIM'), (80, 4, 'k', 'SIGNAL DISTR')]))
q = new(200, 150, (34, 35, 32)); d = ImageDraw.Draw(q); d.rectangle([3, 3, 196, 146], outline=(84, 85, 80), width=3); text(d, (100, 18), 'SIGNAL DISTRIBUTION', 'n', 15, WH)
for i in range(5): x = 26 + i * 37; d.line([x, 60, x, 42], fill=(210, 208, 200), width=7); text(d, (x, 74), ['1', '2', '3', 'INT', 'NAV'][i], 'n', 13, WH)
for x in (52, 148): d.ellipse([x - 22, 88, x + 22, 132], fill=(8, 8, 8), outline=(90, 90, 86), width=2); d.line([x, 110, x + 10, 94], fill=WH, width=4)
put('ics', grain(q, 3))

# ---------- stencils and placards ----------
def stencil(name, w, h, bg, fg, rows, spots=60, frame=0):
    q = new(w, h, bg); d = ImageDraw.Draw(q)
    if frame: d.rectangle([frame, frame, w - 1 - frame, h - 1 - frame], outline=fg, width=3)
    for (s, k, size, x, y) in rows: text(d, (x * w, y * h), s, k, size, fg)
    put(name, grain(q, 4, spots, .45, len(todo)))
OD = (74, 78, 52); YE = (206, 174, 62)
stencil('ammo', 300, 190, OD, YE, [('200 CARTRIDGES', 'st', 34, .5, .20), ('7.62 MM NATO', 'st', 36, .5, .47), ('M80 & M62  LINKED', 'st', 25, .5, .72), ('LOT LC-12', 'st', 20, .5, .90)], 90)
stencil('m79', 260, 120, OD, YE, [('40 MM', 'st', 46, .5, .30), ('CTG  HE  M406', 'st', 28, .5, .74)], 70)
stencil('meal', 420, 250, (168, 136, 92), (40, 34, 28), [('MEAL, COMBAT,', 's', 40, .5, .16), ('INDIVIDUAL', 's', 44, .5, .36), ('12 MEALS', 'b', 30, .5, .62), ('CASE 27 OF 40', 'st', 26, .5, .84)], 30, 8)
stencil('meal2', 420, 250, (162, 130, 88), (40, 34, 28), [('U.S. ARMY SUBSISTENCE', 'b', 28, .5, .16), ('MEAL, COMBAT, INDIVIDUAL', 'st', 28, .5, .44), ('THIS SIDE UP', 'b', 30, .5, .80)], 40)
stencil('water', 260, 110, OD, (214, 212, 196), [('POTABLE WATER', 'st', 34, .5, .5)], 70)
stencil('firstaid', 230, 150, (92, 94, 62), (24, 26, 18), [('FIRST AID KIT', 'b', 25, .5, .18), ('AERONAUTIC', 'b', 19, .5, .84)], 20)
d = ImageDraw.Draw(todo[-1][1]); x0 = y0 = 0; d.rectangle([x0 + 90, y0 + 62, x0 + 140, y0 + 78], fill=(150, 34, 26)); d.rectangle([x0 + 107, y0 + 45, x0 + 123, y0 + 95], fill=(150, 34, 26))
stencil('exit', 330, 90, (176, 142, 34), (26, 24, 18), [('NO SMOKING', 'b', 40, .5, .34), ('FASTEN SEAT BELT', 'n', 23, .5, .76)], 50, 5)
stencil('danger', 330, 110, (150, 34, 24), (232, 228, 212), [('DANGER', 'b', 44, .5, .32), ('MOVING PARTS BEHIND PANEL', 'n', 21, .5, .78)], 50, 5)
stencil('load', 330, 200, (38, 40, 36), (206, 203, 186), [('CARGO TIE-DOWN', 'n', 28, .5, .14), ('MAX FLOOR LOAD 100 LB / SQ FT', 'n', 19, .5, .34), ('FITTINGS 1250 LB VERTICAL', 'n', 19, .5, .52), ('SECURE ALL LOOSE ARTICLES', 'n', 19, .5, .70), ('BEFORE FLIGHT', 'n', 19, .5, .87)], 30, 5)
stencil('plate', 170, 90, (128, 128, 122), (34, 34, 32), [('ARMOR SEAT ASSY', 'n', 16, .5, .22), ('SER 04471  1967', 'ty', 15, .5, .52), ('INSPECTED', 'n', 14, .5, .80)], 40, 4)
stencil('extin', 150, 190, (222, 216, 196), (60, 22, 16), [('FIRE', 'b', 42, .5, .20), ('EXTINGUISHER', 'n', 19, .5, .42), ('PULL PIN', 'n', 20, .5, .64), ('AIM AT BASE', 'n', 18, .5, .82)], 20, 4)
stencil('name', 360, 70, (62, 66, 46), (206, 203, 180), [('SP4  "COUGAR"  27', 'pen', 42, .5, .5)], 30)

# ---------- things from home ----------
def polaroid(name, draw, words):
    q = new(250, 300, (226, 220, 200)); p = new(216, 206, (120, 150, 170)); draw(ImageDraw.Draw(p), p); p = grain(p.filter(ImageFilter.GaussianBlur(.9)), 7, 14, .25, len(todo)); a = np.asarray(p).astype(float); a = a * .82 + np.array([44, 34, 14]); q.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (17, 17)); text(ImageDraw.Draw(q), (125, 262), words, 'pen', 34, (40, 44, 84)); put(name, grain(q, 4, 12, .2, 3))
def lake(d, p):
    for y in range(206): t = y / 206; d.line([0, y, 216, y], fill=(int(236 - 90 * t), int(178 - 60 * t), int(120 + 10 * t)) if y < 96 else (int(150 - 60 * (t - .4)), int(120 - 40 * (t - .4)), int(110)))
    d.ellipse([140, 60, 166, 86], fill=(255, 236, 170)); d.polygon([(0, 96), (0, 74), (40, 62), (86, 80), (130, 70), (180, 84), (216, 72), (216, 98), (0, 98)], fill=(44, 52, 40))
    for i in range(16): y = 100 + i * 6; w = 4 + i * 1.8; d.line([152 - w + R.random() * 8, y, 152 + w, y], fill=(250, 214, 150), width=2)
    d.polygon([(18, 206), (62, 120), (74, 120), (66, 206)], fill=(74, 54, 38)); [d.line([22 + i * 5, 200 - i * 9, 66, 200 - i * 9], fill=(48, 34, 24), width=1) for i in range(8)]
    d.ellipse([92, 92, 108, 108], fill=(34, 26, 22)); d.polygon([(86, 158), (90, 110), (110, 110), (116, 158)], fill=(110, 40, 32)); d.rectangle([90, 156, 100, 196], fill=(38, 44, 66)); d.rectangle([104, 156, 114, 196], fill=(38, 44, 66)); d.line([112, 120, 150, 102], fill=(200, 160, 120), width=6); d.line([148, 104, 148, 118], fill=(40, 40, 40), width=1)
    d.ellipse([139, 116, 158, 150], fill=(66, 84, 44)); d.ellipse([145, 118, 157, 148], fill=(190, 186, 140)); d.polygon([(142, 158), (149, 146), (156, 158)], fill=(66, 84, 44)); d.ellipse([147, 120, 151, 124], fill=(10, 10, 10))
polaroid('bass', lake, "Dad's lake, '66")
def couple(d, p):
    for y in range(206): t = y / 206; d.line([0, y, 216, y], fill=(int(150 + 40 * t), int(178 + 14 * t), int(196 - 30 * t)))
    d.rectangle([0, 128, 216, 206], fill=(92, 116, 58)); d.rectangle([16, 54, 134, 134], fill=(222, 216, 200)); d.polygon([(6, 58), (75, 20), (144, 58)], fill=(108, 62, 50)); d.rectangle([62, 88, 84, 134], fill=(74, 92, 116)); [d.rectangle([x, 74, x + 20, 100], fill=(90, 110, 124)) for x in (28, 100)]
    d.ellipse([146, 72, 170, 100], fill=(96, 56, 34)); d.ellipse([149, 76, 167, 100], fill=(232, 192, 160)); d.polygon([(140, 160), (150, 102), (166, 102), (176, 160)], fill=(216, 188, 70)); d.rectangle([150, 160, 156, 192], fill=(226, 190, 160)); d.rectangle([161, 160, 167, 192], fill=(226, 190, 160)); d.ellipse([186, 158, 210, 178], fill=(150, 104, 58)); d.ellipse([200, 148, 214, 164], fill=(150, 104, 58))
polaroid('home', couple, 'come home soon')
q = new(260, 330, (232, 226, 206)); d = ImageDraw.Draw(q); d.rectangle([0, 0, 260, 66], fill=(156, 40, 30)); text(d, (130, 34), 'OCTOBER 1968', 's', 30, (240, 234, 214))
for i in range(31):
    c, r = (i + 2) % 7, (i + 2) // 7; x, y = 8 + c * 35, 78 + r * 48; d.rectangle([x, y, x + 34, y + 46], outline=(120, 112, 96)); text(d, (x + 9, y + 11), str(i + 1), 'n', 16, (40, 36, 30))
    if i < 19: j = lambda: R.uniform(-3, 3); d.line([x + 6 + j(), y + 14 + j(), x + 29 + j(), y + 40 + j()], fill=(150, 26, 20), width=4); d.line([x + 29 + j(), y + 14 + j(), x + 6 + j(), y + 40 + j()], fill=(150, 26, 20), width=4)
    if i == 27: d.ellipse([x - 2, y - 2, x + 38, y + 47], outline=(28, 50, 130), width=4)
put('calendar', grain(q, 5, 14, .25, 5))
# the worst hand in the valley: five cards, one short of everything
def suit(d, k, x, y, s):
    c = (168, 30, 26) if k in 'hd' else (18, 18, 20)
    if k == 'd': d.polygon([(x, y - s * 1.25), (x + s * .9, y), (x, y + s * 1.25), (x - s * .9, y)], fill=c)
    elif k == 'h': d.ellipse([x - s, y - s * .9, x + s * .06, y + s * .2], fill=c); d.ellipse([x - s * .06, y - s * .9, x + s, y + s * .2], fill=c); d.polygon([(x - s * .94, y - s * .08), (x + s * .94, y - s * .08), (x, y + s * 1.2)], fill=c)
    elif k == 'c': [d.ellipse([x + a * s - s * .5, y + b * s - s * .5, x + a * s + s * .5, y + b * s + s * .5], fill=c) for a, b in ((0, -.6), (-.52, .2), (.52, .2))]; d.polygon([(x, y), (x + s * .35, y + s * 1.1), (x - s * .35, y + s * 1.1)], fill=c)
    else: d.ellipse([x - s, y - s * .35, x + s * .06, y + s * .75], fill=c); d.ellipse([x - s * .06, y - s * .35, x + s, y + s * .75], fill=c); d.polygon([(x, y - s * 1.25), (x + s * .92, y + .02 * s), (x - s * .92, y + .02 * s)], fill=c); d.polygon([(x, y + s * .2), (x + s * .4, y + s * 1.2), (x - s * .4, y + s * 1.2)], fill=c)
for n, (v, k) in enumerate((('2', 'h'), ('5', 'c'), ('7', 'd'), ('9', 'h'), ('J', 's'))):
    q = new(100, 140, (236, 232, 218)); d = ImageDraw.Draw(q); d.rounded_rectangle([1, 1, 98, 138], 8, outline=(150, 146, 134), width=2); c = (168, 30, 26) if k in 'hd' else (18, 18, 20); text(d, (16, 19), v, 's', 28, c); text(d, (84, 121), v, 's', 28, c); suit(d, k, 16, 43, 7); suit(d, k, 84, 97, 7)
    for i in range({'J': 1}.get(v, int(v) if v != 'J' else 1)): m = {'J': 1}.get(v) or int(v); (suit(d, k, 50, 70, 22) if m == 1 else suit(d, k, [35, 65][i % 2] if i < m - m % 2 else 50, 28 + 84 * (i // 2) / max(1, (m // 2) - (0 if m % 2 else 1) or 1) if i < m - m % 2 else 70, 8))
    put(f'card{n}', grain(q, 4, 14, .25, 6 + n))
q = new(150, 225, (226, 220, 202)); d = ImageDraw.Draw(q); d.rectangle([0, 0, 150, 44], fill=(38, 74, 58)); d.ellipse([22, 66, 128, 172], fill=(38, 74, 58)); d.ellipse([32, 76, 118, 162], fill=(214, 172, 60)); text(d, (75, 119), 'VALLEY', 's', 21, (38, 40, 30)); text(d, (75, 196), 'FILTERS', 'n', 24, (38, 74, 58)); text(d, (75, 22), '20 CIGARETTES', 'n', 18, (230, 224, 206)); put('smokes', grain(q, 5, 20, .25, 7))
q = new(170, 240, (34, 40, 30)); d = ImageDraw.Draw(q); d.rectangle([6, 6, 163, 233], outline=(176, 146, 70), width=3); text(d, (85, 74), 'NEW', 's', 34, (196, 164, 84)); text(d, (85, 112), 'TESTAMENT', 's', 25, (196, 164, 84)); d.rectangle([80, 146, 90, 206], fill=(196, 164, 84)); d.rectangle([64, 162, 106, 172], fill=(196, 164, 84)); put('testament', grain(q, 4, 26, .3, 8))
q = new(420, 190, (150, 24, 26)); d = ImageDraw.Draw(q); d.rectangle([0, 0, 34, 190], fill=(224, 176, 46)); text(d, (196, 95), 'KANSAS CITY', 'st', 50, (234, 190, 62)); put('pennant', grain(q, 6, 20, .25, 9))
CW = 1300; q = new(CW, 230, (104, 102, 72)); d = ImageDraw.Draw(q)        # the camouflage cover, all the way round, with the writing at the front
for i in range(150):
    x, y, c = R.random() * CW, R.random() * 230, R.choice([(86, 90, 56), (118, 106, 70), (66, 74, 46), (92, 74, 48), (86, 90, 56)])
    for _ in range(4): a, b, e, f = R.uniform(-20, 20), R.uniform(-12, 12), R.uniform(12, 30), R.uniform(7, 18); [d.ellipse([x + a - e + o, y + b - f, x + a + e + o, y + b + f], fill=c) for o in (-CW, 0, CW)]
q = q.filter(ImageFilter.GaussianBlur(2.2)); d = ImageDraw.Draw(q); text(d, (CW / 2, 98), 'SHORT!', 'pen', 92, (14, 14, 13)); text(d, (CW / 2, 156), '8 DAYS & A WAKE UP', 'pen', 40, (14, 14, 13)); put('helmet', grain(q, 6))
q = new(300, 180, (28, 28, 30)); d = ImageDraw.Draw(q); d.rectangle([6, 6, 293, 173], outline=(190, 188, 180), width=4)
for i in range(11): d.line([20, 26 + i * 13, 150, 26 + i * 13], fill=(96, 96, 96), width=6)
d.rectangle([166, 24, 280, 74], fill=(222, 214, 190)); [d.line([174 + i * 10, 30, 174 + i * 10, 44], fill=(40, 40, 40), width=2) for i in range(11)]; text(d, (223, 58), '54 70 100 160', 'n', 15, (40, 40, 40)); d.line([214, 26, 214, 72], fill=(190, 30, 20), width=3); [d.ellipse([x - 20, 98, x + 20, 138], fill=(180, 178, 170), outline=(60, 60, 60), width=3) for x in (196, 252)]; text(d, (224, 156), 'TRANSISTOR 6', 'n', 17, (214, 208, 190)); put('radio', grain(q, 4))
q = new(240, 340, (214, 172, 74)); d = ImageDraw.Draw(q); d.rectangle([0, 210, 240, 340], fill=(120, 70, 40)); d.ellipse([150, 40, 206, 96], fill=(240, 226, 160)); d.polygon([(30, 250), (60, 130), (76, 130), (90, 180), (150, 170), (176, 250)], fill=(40, 28, 22)); d.ellipse([56, 104, 82, 134], fill=(40, 28, 22)); d.polygon([(44, 112), (94, 108), (80, 98), (60, 98)], fill=(40, 28, 22)); text(d, (120, 34), 'LAST TRAIN', 's', 34, (110, 26, 20)); text(d, (120, 66), 'TO ABILENE', 's', 32, (110, 26, 20)); text(d, (120, 312), '35c', 's', 26, (230, 206, 130)); put('book', grain(q, 6, 24, .3, 11))
q = new(300, 180, (226, 218, 196)); d = ImageDraw.Draw(q); [d.polygon([(i * 24, 0), (i * 24 + 12, 0), (i * 24 + 6, 8), (i * 24 - 6, 8)], fill=[(170, 40, 34), (40, 60, 120)][i % 2]) for i in range(14)]; text(d, (150, 100), 'Free', 'pen', 30, (40, 44, 90)); text(d, (150, 128), 'APO San Francisco', 'pen', 30, (40, 44, 90)); put('letter', grain(q, 5, 14, .25, 12))
q = new(330, 150, OD); d = ImageDraw.Draw(q); n = 0; text(d, (116, 22), 'FLIGHTS', 'st', 30, (222, 220, 206))
for g in range(4):
    for i in range(4 if g < 3 else 2): x = 28 + g * 76 + i * 13; d.line([x + R.uniform(-2, 2), 48, x + R.uniform(-2, 2), 116], fill=(222, 220, 206), width=5)
    if g < 3: d.line([20 + g * 76, 108, 78 + g * 76, 56], fill=(222, 220, 206), width=5)
a = np.asarray(q).astype(float); r = np.random.default_rng(3); m = (r.random(a.shape[:2]) < .30)[..., None]; q = Image.fromarray(np.where(m, np.array(OD, float), a).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.6)); put('tally', q)
used = pack(); S.save(sys.argv[1], quality=88, method=6); json.dump(where, open(here + '/decals.json', 'w'), separators=(',', ':')); print(len(where), 'pieces, used to row', used, os.path.getsize(sys.argv[1]))
if len(sys.argv) > 2: S.save(sys.argv[2])

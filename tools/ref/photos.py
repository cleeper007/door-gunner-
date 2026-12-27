"""Finds real photographs to compare the game with, and lays them out on contact sheets.

   Uses Open Images, a public set of labelled photographs. The labels were checked by people, so 'palm tree' really is one.

     python tools/ref/photos.py words paddy                  list the labels with 'paddy' in them, and how many photos each has
     python tools/ref/photos.py get OUT 'palm tree' explosion 'jungle+river'   up to 24 photos of each, a sheet for each.
                                                             a+b means photos that show both
     python tools/ref/photos.py get OUT 'palm tree' --count 48 --cols 8
     python tools/ref/photos.py show OUT ID ID ...           only these photos, bigger, on OUT/board.jpg

   Needs pillow. Photos go to OUT/img and the label lists to OUT/lists. They belong to the people who took them:
   look at them, do not put them in the game or in git."""
import argparse, collections, concurrent.futures as cf, csv, io, os, sys, urllib.request
from PIL import Image, ImageDraw

LISTS = {'classes.csv': 'https://storage.googleapis.com/openimages/v7/oidv7-class-descriptions.csv',
         'validation.csv': 'https://storage.googleapis.com/openimages/v7/oidv7-val-annotations-human-imagelabels.csv',
         'test.csv': 'https://storage.googleapis.com/openimages/v7/oidv7-test-annotations-human-imagelabels.csv'}

def fetch(url): return urllib.request.urlopen(url, timeout=120).read()

def lists(out):
    d = os.path.join(out, 'lists'); os.makedirs(d, exist_ok=True)
    for n, u in LISTS.items():
        f = os.path.join(d, n)
        if not os.path.exists(f): print('Fetching the label list', n); open(f, 'wb').write(fetch(u))
    names = {r[0]: r[1].lower() for r in csv.reader(open(os.path.join(d, 'classes.csv'))) if len(r) > 1}
    hit = collections.defaultdict(dict)
    for part in ('test', 'validation'):
        for r in csv.DictReader(open(os.path.join(d, part + '.csv'))):
            if float(r['Confidence']) == 1: hit[names.get(r['LabelName'], '?')][r['ImageID']] = part
    return hit

def photo(out, i, part):
    f = os.path.join(out, 'img', i + '.jpg')
    if os.path.exists(f): return f
    for p in ([part] if part else ['test', 'validation']):
        try:
            im = Image.open(io.BytesIO(fetch(f'https://s3.amazonaws.com/open-images-dataset/{p}/{i}.jpg'))).convert('RGB'); im.thumbnail((1600, 1600)); im.save(f, quality=90); return f
        except Exception: pass

def sheet(files, to, cols, w):
    h = int(w * .72); rows = -(-len(files) // cols); S = Image.new('RGB', (w * cols, h * rows)); d = ImageDraw.Draw(S)
    for n, f in enumerate(files):
        x, y = n % cols * w, n // cols * h; im = Image.open(f); im.thumbnail((w - 4, h - 14)); S.paste(im, (x, y)); d.text((x + 2, y + h - 13), os.path.basename(f)[:-4], fill=(255, 255, 0))
    S.save(to, quality=88); print(to, len(files), 'photos')

A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); A.add_argument('do', choices=['words', 'get', 'show']); A.add_argument('rest', nargs='+')
A.add_argument('--count', type=int, default=24); A.add_argument('--cols', type=int, default=6); A.add_argument('--wide', type=int, default=320); A.add_argument('--lists', default=None, help='a folder that already has the label lists')
a = A.parse_args()
if a.do == 'words':
    hit = lists(a.lists or os.path.join(os.path.expanduser('~'), '.cache', 'door-gunner-ref'))
    for k in sorted(k for k in hit if k and any(w.lower() in k for w in a.rest)): print(f'{len(hit[k]):6}  {k}')
else:
    out, want = a.rest[0], a.rest[1:]; os.makedirs(os.path.join(out, 'img'), exist_ok=True)
    if a.do == 'show':
        with cf.ThreadPoolExecutor(12) as ex: L = [f for f in ex.map(lambda i: photo(out, i, None), want) if f]
        sheet(L, os.path.join(out, 'board.jpg'), min(a.cols, 3, len(L)), 640)
    else:
        hit = lists(a.lists or os.path.join(os.path.expanduser('~'), '.cache', 'door-gunner-ref'))
        for w in want:
            sets = [hit.get(x.strip().lower(), {}) for x in w.split('+')]; ids = [i for i in sets[0] if all(i in s for s in sets)][:a.count]
            if not ids: print(f'Nothing is labelled {w}. Try: words {w.split("+")[0].split()[0]}'); continue
            with cf.ThreadPoolExecutor(16) as ex: L = [f for f in ex.map(lambda i: photo(out, i, sets[0][i]), ids) if f]
            sheet(L, os.path.join(out, w.replace(' ', '_') + '.jpg'), a.cols, a.wide)

"""python3 tools/ui/stills.py SHOTS [game dir]    the still behind the loader, the share picture and the icons, from pictures the game takes of itself

First take the pictures, all from the title shot just after it fades in:
  T='js:{const P=300/13;for(let i=0;i<700;i++){const k=G.U.uTime.value%P;if(k>.75&&k<.85)break;G.step(.05)}}'
  node tools/studio/studio.js run SHOTS "size:1600x900,$T,shot:wide" "size:780x1400,$T,shot:tall" "size:1200x630,$T,js:document.querySelectorAll('#title .list;;#title .keys').forEach(e=>e.remove()),page:share" "size:1024x1024,free:dusk,$ICON,cam:icon:$CAM"
$ICON and $CAM are at the foot of this file: one ship against the sun.
"""
import sys, os
from PIL import Image, ImageEnhance
src, root = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else '.'
im = lambda n: Image.open(f'{src}/{n}.png').convert('RGB')
def put(i, f, **k): i.save(f'{root}/img/{f}', **k); print(f, i.size, os.path.getsize(f'{root}/img/{f}'))
put(im('wide').resize((1120, 630), Image.LANCZOS), 'title.webp', quality=56, method=6)
put(im('tall').resize((468, 840), Image.LANCZOS), 'title_p.webp', quality=52, method=6)
put(im('share').resize((1200, 630), Image.LANCZOS), 'share.jpg', quality=78, optimize=True, progressive=True)
# the icons: the smaller the square, the closer the ship. The mask version leaves room, so a round cut never takes the tail off
big = im('icon'); W = big.width
def icon(half, n):
    h, x, y = int(W * half), int(W * .50), int(W * .53); i = big.crop((x - h, y - h, x + h, y + h)).resize((n, n), Image.LANCZOS); return ImageEnhance.Contrast(i).enhance(1.25)
for half, n, f in ((.33, 512, 'icon.png'), (.45, 512, 'icon-mask.png'), (.32, 192, 'icon-192.png'), (.32, 180, 'icon-180.png'), (.265, 32, 'icon-32.png')): put(icon(half, n) if n < 100 else icon(half, n).quantize(256, Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG), f, optimize=True)

ICON = 'js:{const h=G.models.huey();G.debug.scene.add(h);h.position.set(0;;60;;0);h.rotation.set(0;;-.23;;0);h.rotateZ(-.12);h.userData.spin(.045)}'
CAM = '6.6/56/21.6/-.6/60.6/0/42'

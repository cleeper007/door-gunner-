# The two photographs from home, taken of small scenes built here, so they read as prints and not as drawings. Used by decals.py
# Quick look: python3 photos.py OUT.png
import bpy, math, random, sys, os, tempfile
from mathutils import Vector, Matrix, noise as mn
from PIL import Image

def scene():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 48; s.cycles.use_denoising = True; s.cycles.seed = 66; s.view_settings.view_transform = 'Standard'; return s
def mat(c, rough=.9, spec=.2, emit=None):
    m = bpy.data.materials.new('m'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = spec; return m
def mesh(V, F, m, smooth=False):
    me = bpy.data.meshes.new('p'); me.from_pydata(V, [], F); me.materials.append(m); me.polygons.foreach_set('use_smooth', [smooth] * len(F)); o = bpy.data.objects.new('p', me); bpy.context.scene.collection.objects.link(o); return o
def box(w, d, h, at, m, rz=0):
    c, s = math.cos(rz), math.sin(rz); V = [(at[0] + x * c - y * s, at[1] + x * s + y * c, at[2] + z) for z in (-h / 2, h / 2) for x, y in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]
    return mesh(V, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m)
def limb(a, b, r0, r1, m, n=10):
    """a rounded, tapering piece from a to b: what people and dogs are made of"""
    a, b = Vector(a), Vector(b); ax = (b - a).normalized(); u = ax.orthogonal().normalized(); v = ax.cross(u); V, F = [], []
    rings = [(a - ax * r0 * math.cos(t), r0 * math.sin(t)) for t in (.15, .6, 1.1)] + [(a, r0), (a.lerp(b, .5), (r0 + r1) / 2 * 1.04), (b, r1)] + [(b + ax * r1 * math.cos(t), r1 * math.sin(t)) for t in (1.1, .6, .15)]
    for p, r in rings: V += [p + (u * math.cos(i / n * 6.2832) + v * math.sin(i / n * 6.2832)) * r for i in range(n)]
    for k in range(len(rings) - 1): F += [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for i in range(n)]
    return mesh(V, F, m, True)
def leaves(R, c, r, count, size, m, lumps=.35):
    """a crown of small leaves, lumpy at the edge"""
    V, F = [], []
    for i in range(count):
        d = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized(); k = R.random() ** .25 * (1 + lumps * mn.noise(d * 2.3 + Vector(c)) * 2); p = Vector(c) + Vector((d.x * r[0], d.y * r[1], d.z * r[2])) * k; n = len(V)
        V += [p + Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized() * size for _ in range(3)]; F.append((n, n + 1, n + 2))
    return mesh(V, F, m)
def sky(horizon, top, cloud, amount, strength=1.0):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; t = N.new('ShaderNodeTexCoord'); s = N.new('ShaderNodeSeparateXYZ'); L.new(t.outputs['Generated'], s.inputs[0])
    r = N.new('ShaderNodeMapRange'); r.inputs[2].default_value = .34; L.new(s.outputs[2], r.inputs[0]); a = N.new('ShaderNodeMix'); a.data_type = 'RGBA'; L.new(r.outputs[0], a.inputs[0]); a.inputs[6].default_value = (*horizon, 1); a.inputs[7].default_value = (*top, 1)
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.6, 1.6, 6.5); L.new(t.outputs['Generated'], mp.inputs[0]); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.2; n.inputs['Detail'].default_value = 9; n.inputs['Roughness'].default_value = .62; L.new(mp.outputs[0], n.inputs['Vector'])
    q = N.new('ShaderNodeMapRange'); q.inputs[1].default_value = .50; q.inputs[2].default_value = .70; q.inputs[4].default_value = amount; L.new(n.outputs['Fac'], q.inputs[0]); b = N.new('ShaderNodeMix'); b.data_type = 'RGBA'; L.new(q.outputs[0], b.inputs[0]); L.new(a.outputs[2], b.inputs[6]); b.inputs[7].default_value = (*cloud, 1)
    bg = N['Background']; L.new(b.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = strength
def sun(az, el, energy, color, size=.02):
    l = bpy.data.lights.new('s', 'SUN'); l.energy = energy; l.color = color; l.angle = size; o = bpy.data.objects.new('s', l); bpy.context.scene.collection.objects.link(o); o.rotation_mode = 'QUATERNION'; a, e = math.radians(az), math.radians(el); o.rotation_quaternion = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))).to_track_quat('Z', 'Y')
def shoot(eye, at, lens, w, h):
    s = bpy.context.scene; c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(c); s.camera = c; c.location = eye; c.rotation_euler = (Vector(at) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lens; s.render.resolution_x, s.render.resolution_y = w, h
    f = os.path.join(tempfile.mkdtemp(), 'p.png'); s.render.filepath = f; bpy.ops.render.render(write_still=True); im = Image.open(f).convert('RGB'); im.load(); os.remove(f); return im

def lake(w, h):
    """Dad's lake: a man fishing from a rowboat on still water, the far shore dark against an evening sky. The camera looks along +y"""
    scene(); R = random.Random(66); sky((1.0, .60, .30), (.20, .33, .52), (.95, .50, .36), .8, .95); sun(24, 9, 2.6, (1, .62, .34))
    water = mat((.012, .020, .022), .03, .5); N, L = water.node_tree.nodes, water.node_tree.links; t = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.55, 1.9, 1); L.new(t.outputs['Object'], mp.inputs[0]); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.0; n.inputs['Detail'].default_value = 3; L.new(mp.outputs[0], n.inputs['Vector']); bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .10; bp.inputs['Distance'].default_value = .30; L.new(n.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs[0], N['Principled BSDF'].inputs['Normal'])
    mesh([(-400, -20, 0), (400, -20, 0), (400, 600, 0), (-400, 600, 0)], [(0, 1, 2, 3)], water)
    dark, mid = mat((.030, .050, .022)), mat((.058, .080, .030))
    for i in range(70): x = -62 + i * 1.8 + R.uniform(-1, 1); k = 1.1 + mn.noise(Vector((i * .17, 2, 0))) * .9; leaves(R, (x, 95 + R.uniform(-4, 6), 2.0 * k), (R.uniform(1.6, 3), 2, R.uniform(2.2, 4) * k), 420, .42, dark if i % 3 else mid)
    for i in range(9): x = -40 + R.uniform(0, 30); box(.001, .001, .001, (x, 90, 0), dark); [limb((x, 92, z), (x, 92, z + 1.1), 1.0 - z * .11, .05, dark, 8) for z in (2, 3.2, 4.4, 5.6, 6.8)]      # a few pines
    box(200, 6, 1.2, (0, 99, .2), dark)
    for d, c, hh in ((230, (.075, .085, .110), 17), (380, (.16, .15, .19), 36)):     # hills behind, paler the farther they are
        V = []; [V.extend(((x, d, -2), (x, d, hh * (.35 + .9 * abs(mn.noise(Vector((x / d * 2.6, d * .01, 0))) + .14 * mn.noise(Vector((x / d * 17, 5, 0)))))))) for x in range(-d, d + 1, d // 60)]; mesh(V, [(i, i + 2, i + 3, i + 1) for i in range(0, len(V) - 2, 2)], mat((0, 0, 0), 1, 0)); b = bpy.context.scene.collection.objects[-1].data.materials[0].node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = 1.6
    wood, shirt, skin, hat = mat((.16, .085, .040), .7), mat((.17, .035, .022)), mat((.30, .15, .085)), mat((.10, .075, .040))
    bx, by = .55, 9.2
    sec = [(-1.65, .02, .40), (-1.3, .36, .34), (-.6, .55, .30), (.2, .58, .29), (.9, .50, .31), (1.45, .30, .37), (1.85, .03, .48)]     # boat: station, half beam, height of the gunwale
    V = []; F = []
    for x, b, z in sec: V += [(bx + x, by - b, z), (bx + x, by - b * .72, .02), (bx + x, by + b * .72, .02), (bx + x, by + b, z)]
    for i in range(len(sec) - 1): a = i * 4; F += [(a + j, a + j + 4, a + j + 5, a + j + 1) for j in range(3)]
    mesh(V, F, wood, False)
    for s in (0, 3):
        for i in range(len(sec) - 1): limb(V[i * 4 + s], V[i * 4 + 4 + s], .028, .028, mat((.55, .50, .40)), 6)
    limb((bx + .25, by, .30), (bx + .20, by, .84), .17, .20, shirt); limb((bx + .20, by, 1.02), (bx + .19, by, 1.07), .105, .10, skin); limb((bx + .19, by, 1.14), (bx + .19, by, 1.19), .10, .075, hat); limb((bx + .19, by, 1.135), (bx + .19, by, 1.14), .17, .17, hat)     # body, head, crown and brim
    for s in (-1, 1): limb((bx + .20, by + s * .18, .84), (bx - .06, by + s * .17, .60), .070, .055, shirt); limb((bx - .06, by + s * .17, .60), (bx - .36, by + s * .06, .68), .050, .035, skin); limb((bx + .28, by + s * .12, .34), (bx - .22, by + s * .15, .40), .095, .08, hat)
    limb((bx - .36, by, .68), (bx - 2.3, by + .2, 1.75), .012, .005, hat, 5); limb((bx - 2.3, by + .2, 1.75), (bx - 2.9, by + .2, .0), .003, .003, mat((.6, .6, .6)), 4)
    pole = mat((.075, .048, .028))
    for x, y, z in ((-2.05, 5.6, .75), (-2.55, 7.2, .60)): limb((x, y, -.3), (x, y, z), .10, .085, pole, 9)     # old pilings
    return shoot((0, 0, 1.95), (0, 10, 1.05), 44, w, h)

def home(w, h):
    """come home soon: the white house, the big tree, her on the walk and the dog"""
    scene(); R = random.Random(68); sky((.62, .72, .82), (.16, .30, .60), (.95, .95, .93), .9, .9); sun(215, 36, 3.6, (1, .90, .76))
    white, shade, roof, dark, glass, brick = mat((.72, .70, .62), .8), mat((.34, .33, .30), .8), mat((.085, .052, .045), .7), mat((.015, .018, .022)), mat((.03, .045, .06), .08, .6), mat((.20, .065, .040))
    lawn = mat((.085, .125, .030)); mesh([(-60, -10, 0), (60, -10, 0), (60, 90, 0), (-60, 90, 0)], [(0, 1, 2, 3)], lawn)
    g1, g2 = mat((.10, .165, .032)), mat((.17, .19, .05))
    for m in (g1, g2):
        V, F = [], []
        for i in range(7000):
            y = R.random() ** 1.7 * 16 + 1.5; x = R.uniform(-.75, .75) * y; s = R.uniform(.035, .09); n = len(V); V += [(x - .008, y, 0), (x + .008, y, 0), (x + R.uniform(-.03, .03), y, s)]; F.append((n, n + 1, n + 2))
        mesh(V, F, m)
    mesh([(-1.45, 0, .006), (-.45, 0, .006), (.10, 16.4, .006), (-.75, 16.4, .006)], [(0, 1, 2, 3)], mat((.30, .25, .17)))     # the walk
    for i in range(46): x = -46 + i * 2.1 + R.uniform(-1, 1); k = 1 + mn.noise(Vector((i * .23, 7, 0))); leaves(R, (x, 58 + R.uniform(-5, 5), 1.3 * k + .5), (R.uniform(1.5, 2.6), 2, 1.6 * k + 1), 500, .34, mat((.045, .075, .040)))     # the woods behind
    X, Y = -.4, 19.5; box(8.0, 5.0, 3.6, (X, Y, 1.8), white)
    for z in [.25 + .19 * i for i in range(18)]: box(8.02, .02, .022, (X, Y - 2.505, z), shade)     # clapboards
    V = [(X - 4.3, Y - 2.8, 3.55), (X + 4.3, Y - 2.8, 3.55), (X + 4.3, Y, 5.75), (X - 4.3, Y, 5.75), (X - 4.3, Y + 2.8, 3.55), (X + 4.3, Y + 2.8, 3.55)]
    mesh(V, [(0, 1, 2, 3), (3, 2, 5, 4), (0, 3, 4), (1, 5, 2)], roof); box(.5, .5, 1.3, (X + 2.3, Y, 5.4), brick)
    for x, z in ((-2.9, 1.65), (2.0, 1.65), (3.2, 1.65), (-1.5, 3.0), (1.6, 3.0)):
        hh = 1.25 if z < 2 else .75; box(.82, .06, hh + .14, (X + x, Y - 2.52, z), white); box(.66, .06, hh, (X + x, Y - 2.56, z), glass); box(.05, .02, hh, (X + x, Y - 2.60, z), white); box(.66, .02, .05, (X + x, Y - 2.60, z), white)
    box(.95, .06, 2.1, (X - .35, Y - 2.52, 1.25), dark)
    box(6.2, 1.9, .22, (X - .6, Y - 3.45, .11), shade); box(6.5, 2.1, .14, (X - .6, Y - 3.45, 2.55), roof); [box(.11, .11, 2.3, (X + x, Y - 4.3, 1.35), white) for x in (-3.55, -1.65, .65, 2.35)]     # porch
    bark = mat((.075, .050, .032)); limb((5.3, 15.5, 0), (5.1, 15.5, 3.2), .34, .22, bark); limb((5.1, 15.5, 3.0), (3.9, 15.4, 4.6), .16, .06, bark); limb((5.1, 15.5, 3.0), (6.2, 15.6, 4.9), .17, .07, bark)
    for c, r in (((4.6, 15.5, 5.3), (2.2, 2, 1.5)), ((6.6, 15.8, 4.7), (1.7, 1.6, 1.4)), ((3.3, 15.2, 4.4), (1.3, 1.3, .9)), ((5.6, 15.4, 6.3), (1.6, 1.5, 1.0))): leaves(R, c, r, 2600, .13, g1)
    for x, y in ((-5.2, 16.4), (-4.4, 15.4), (3.4, 16.0), (-7.5, 24), (8.5, 22)): leaves(R, (x, y, .55 if y < 20 else 2.6), (.75, .7, .65) if y < 20 else (2.6, 2, 3.2), 1500, .09 if y < 20 else .25, g1)
    dress, skin, hair = mat((.72, .42, .06), .85), mat((.50, .27, .16)), mat((.085, .030, .012), .6)
    px, py = .62, 7.3
    for s in (-1, 1): limb((px + s * .07, py, .03), (px + s * .075, py, .55), .034, .048, skin)
    limb((px, py, 1.02), (px, py, .60), .10, .20, dress, 16); limb((px, py, 1.04), (px, py, 1.30), .105, .125, dress, 14)
    for s in (-1, 1): limb((px + s * .15, py, 1.33), (px + s * .22, py - .01, 1.08), .042, .033, skin); limb((px + s * .22, py - .01, 1.08), (px + s * .15, py - .08, .90), .030, .022, skin)
    limb((px, py, 1.40), (px, py, 1.46), .040, .04, skin); limb((px, py, 1.55), (px + .005, py, 1.59), .088, .085, skin, 14); limb((px, py + .045, 1.62), (px + .01, py + .05, 1.50), .115, .10, hair, 14); limb((px - .03, py - .01, 1.66), (px + .05, py, 1.65), .07, .065, hair)
    fur = mat((.20, .095, .030), .95); dx = 1.55
    limb((dx, py + .12, .17), (dx - .10, py, .42), .15, .12, fur); limb((dx - .12, py - .02, .42), (dx - .16, py - .04, .60), .075, .06, fur); limb((dx - .17, py - .06, .66), (dx - .20, py - .10, .66), .09, .075, fur); limb((dx - .20, py - .10, .65), (dx - .30, py - .18, .61), .050, .032, fur); limb((dx - .30, py - .18, .615), (dx - .315, py - .19, .615), .02, .018, dark)
    for s in (-.06, .07): limb((dx - .11 + s, py - .08, .02), (dx - .11 + s, py - .02, .36), .030, .042, fur); limb((dx - .14 + s, py - .02, .73), (dx - .12 + s * 1.5, py, .64), .022, .045, fur)
    limb((dx + .10, py + .14, .06), (dx + .34, py + .10, .03), .045, .022, fur)
    return shoot((0, 0, 1.45), (.15, 12, 2.05), 33, w, h)

if __name__ == '__main__':
    a, b = lake(432, 412), home(432, 412); o = Image.new('RGB', (880, 412)); o.paste(a, (0, 0)); o.paste(b, (448, 0)); o.save(sys.argv[1])

# Turns the parts into Blender objects with working materials, for pictures (look.py) and for the light bake (bake.py).
from kit import *
NAMES = ['paint', 'quilt', 'floor', 'canvas', 'crackle', 'metal', 'wood', 'card']; TEX = HERE + '/../../tex/'; METAL_K = [.10, 0, .30, 0, 0, .90, 0, 0, 0, 0, 0]
def material(i, gray=False):
    m = bpy.data.materials.new(f's{i}'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; t = N.new('ShaderNodeAttribute'); t.attribute_name = 'tint'
    if i < 10:
        im = N.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(TEX + ('cb_decal.webp' if i > 7 else f'cb_{NAMES[i]}_c.webp'), check_existing=True); uv = N.new('ShaderNodeUVMap'); uv.uv_map = 'tile'; L.new(uv.outputs[0], im.inputs[0]); x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; L.new(im.outputs[0], x.inputs[6]); L.new(t.outputs[0], x.inputs[7]); L.new(x.outputs[2], b.inputs['Base Color'])
        if i < 8 and not gray:
            nm = N.new('ShaderNodeTexImage'); nm.image = bpy.data.images.load(TEX + f'cb_{NAMES[i]}_n.webp', check_existing=True); nm.image.colorspace_settings.name = 'Non-Color'; L.new(uv.outputs[0], nm.inputs[0]); s = N.new('ShaderNodeSeparateColor'); L.new(nm.outputs[0], s.inputs[0]); L.new(s.outputs[2], b.inputs['Roughness']); c = N.new('ShaderNodeCombineColor'); L.new(s.outputs[0], c.inputs[0]); L.new(s.outputs[1], c.inputs[1]); c.inputs[2].default_value = .97; q = N.new('ShaderNodeNormalMap'); q.uv_map = 'tile'; L.new(c.outputs[0], q.inputs['Color']); L.new(q.outputs[0], b.inputs['Normal'])
    else: L.new(t.outputs[0], b.inputs['Base Color'])
    b.inputs['Metallic'].default_value = 0 if gray else METAL_K[i]
    if i in (8, 9, 10): b.inputs['Roughness'].default_value = .5
    return m
def objects(groups=None, mats=None):
    """one object per group; faces triangulated; returns {group: object}"""
    out = {}
    for g in dict.fromkeys(P['g'] for P in PARTS):
        if groups and g not in groups: continue
        V, F, uv, sf, tint, nr, n = [], [], [], [], [], [], 0
        for P in PARTS:
            if P['g'] != g: continue
            NR = normals(P)
            for f, u, r in zip(P['F'], P['uv'], NR):
                for i in range(1, len(f) - 1): k = (0, i, i + 1); F.append([n + f[j] for j in k]); uv += [u[j] for j in k]; nr += [r[j] for j in k]; sf.append(P['sf']); tint += [P['tint']] * 3
            V.append(P['V']); n += len(P['V'])
        V = np.vstack(V); me = bpy.data.meshes.new(g); me.from_pydata(V.tolist(), [], F); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.uv_layers.new(name='tile'); me.uv_layers['tile'].data.foreach_set('uv', np.array(uv, np.float32).ravel())
        a = me.color_attributes.new('tint', 'FLOAT_COLOR', 'CORNER'); a.data.foreach_set('color', np.c_[np.array(tint, np.float32), np.ones(len(tint), np.float32)].ravel()); me.normals_split_custom_set(np.array(nr).tolist())
        for m in mats or []: me.materials.append(m)
        me.polygons.foreach_set('material_index', np.array(sf, np.int32)); me.update(); o = bpy.data.objects.new(g, me); bpy.context.scene.collection.objects.link(o); out[g] = o
    return out
def fresh(samples=24):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = samples; s.cycles.use_denoising = True; s.view_settings.view_transform = 'Standard'; s.render.threads_mode = 'AUTO'; return s
def world(sky=(.62, .72, .85), gnd=(.16, .17, .09)):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; g = N.new('ShaderNodeTexCoord'); s = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Generated'], s.inputs[0]); r = N.new('ShaderNodeMapRange'); r.inputs[1].default_value, r.inputs[2].default_value = -.03, .03; L.new(s.outputs[1], r.inputs[0]); m = N.new('ShaderNodeMix'); m.data_type = 'RGBA'; L.new(r.outputs[0], m.inputs[0]); m.inputs[6].default_value = (*gnd, 1); m.inputs[7].default_value = (*sky, 1); L.new(m.outputs[2], N['Background'].inputs[0]); return w

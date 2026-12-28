# A quick picture of the model on its own, before any baking: python3 look.py out.png yaw pitch [exposure]   (the view the player has at that aim)
import sys; import scene; from scene import *
SC = fresh(int(sys.argv[5]) if len(sys.argv) > 5 else 20); from build import *
by = {}
for P in PARTS: by[P['g']] = by.get(P['g'], 0) + sum(len(f) - 2 for f in P['F'])
print('triangles', sum(by.values()), by)
objects(mats=[material(i) for i in range(11)]); world()
l = bpy.data.lights.new('sun', 'SUN'); l.energy = 4; l.angle = .01; l.color = (1, .88, .68); o = bpy.data.objects.new('sun', l); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((.3, .5, -.8)).to_track_quat('Z', 'Y'); SC.collection.objects.link(o)
yaw, pit = float(sys.argv[2]), float(sys.argv[3]); m = Euler((pit * .93, yaw, 0), 'YXZ').to_matrix(); m = Matrix.Rotation(yaw, 3, 'Y') @ Matrix.Rotation(pit * .93, 3, 'X'); e = Vector((0, -.385, -.78)) + m @ Vector((0, .247, .92))
c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); SC.collection.objects.link(c); SC.camera = c; c.data.sensor_fit = 'VERTICAL'; c.data.angle = math.radians(54); c.data.clip_start = .01; c.matrix_world = Matrix.Translation(e) @ (Matrix.Rotation(yaw, 3, 'Y') @ Matrix.Rotation(pit, 3, 'X')).to_4x4()
SC.render.resolution_x, SC.render.resolution_y = 960, 540; SC.view_settings.exposure = float(sys.argv[4]) if len(sys.argv) > 4 else 1; SC.render.filepath = os.path.abspath(sys.argv[1]); bpy.ops.render.render(write_still=True)

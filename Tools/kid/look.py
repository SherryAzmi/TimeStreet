import bpy, sys, math
from mathutils import Vector, Matrix
src, out = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
sc = bpy.context.scene
ms = [o for o in sc.objects if o.type == 'MESH']
for o in ms:
    P = [o.matrix_world @ v.co for v in o.data.vertices]
    lo = [min(p[i] for p in P) for i in range(3)]; hi = [max(p[i] for p in P) for i in range(3)]
    print('KID', o.name, len(P), 'tris', sum(len(f.vertices) - 2 for f in o.data.polygons), [m.name for m in o.data.materials], [round(x, 3) for x in lo], [round(x, 3) for x in hi])
print('ARM', [o.name for o in sc.objects if o.type == 'ARMATURE'], [(i.name, i.size[:]) for i in bpy.data.images])
sc.render.engine = 'BLENDER_WORKBENCH'
sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'TEXTURE'
sc.render.resolution_x = 1500; sc.render.resolution_y = 700
P = [o.matrix_world @ v.co for o in ms for v in o.data.vertices]
lo = Vector([min(p[i] for p in P) for i in range(3)]); hi = Vector([max(p[i] for p in P) for i in range(3)]); c = (lo + hi) / 2; s = max(hi - lo)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = s * 1.08; cam.data.clip_start = s * .001; cam.data.clip_end = s * 100
for n, d in (('f', Vector((0, -1, 0))), ('b', Vector((0, 1, 0)))):
    cam.location = c + d * s * 3; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = out + '/kids_%s.png' % n; bpy.ops.render.render(write_still=True)

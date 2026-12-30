import bpy, sys, re
from mathutils import Vector, Matrix
src, out = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
for o in meshes:                                  # bake world transforms, drop parents
    mw = o.matrix_world.copy()
    o.parent = None
    o.matrix_world = Matrix.Identity(4)
    o.data = o.data.copy()
    o.data.transform(mw)
groups = {}
for o in meshes:
    m = re.search(r'-(\d{3})_', o.name)
    groups.setdefault(int(m.group(1)), []).append(o)
print('GROUPS', {k: len(v) for k, v in sorted(groups.items())})
done = []
for k, objs in sorted(groups.items()):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    pts = [v.co for v in o.data.vertices]
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    # pivot: centre of the footprint, 90 cm above the feet (the capsule centre of a story character)
    pivot = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z + 0.9))
    o.data.transform(Matrix.Translation(-pivot))
    o.name = 'SM_Worker_%02d' % k
    o.data.name = o.name
    print('WORKER', o.name, 'height', round(hi.z - lo.z, 2), 'width', round(hi.x - lo.x, 2), 'depth', round(hi.y - lo.y, 2), 'verts', len(o.data.vertices))
    done.append(o)
bpy.ops.object.select_all(action='DESELECT')
for o in done:
    o.select_set(True)
bpy.context.view_layer.objects.active = done[0]
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True)
print('EXPORT_OK')

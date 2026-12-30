import bpy, sys
from mathutils import Vector, Matrix
args = sys.argv[sys.argv.index('--') + 1:]
tree_src, road_src, out = args

def load(src):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=src)
    meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    # keep world transforms, drop parent nodes, bake into vertices
    for o in meshes:
        mw = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = Matrix.Identity(4)
        o.data = o.data.copy()
        o.data.transform(mw)
    return {o.name: o for o in meshes}

def bounds(o):
    xs = [v.co for v in o.data.vertices]
    return (Vector([min(v[i] for v in xs) for i in range(3)]), Vector([max(v[i] for v in xs) for i in range(3)]))

def export(objs, path):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True)

# ---- beech tree: one mesh, pivot at the foot of the trunk
d = load(tree_src)
trunk = d['_Beech_Trunk___Beech_Trunk__0']
leaves = d['_Beech_Leaves___Beech_Leaves__0']
foot = [v.co for v in trunk.data.vertices if v.co.z < 0.25]
c = Vector((sum(v.x for v in foot) / len(foot), sum(v.y for v in foot) / len(foot), 0))
for o in (trunk, leaves):
    o.data.transform(Matrix.Translation(-c))
bpy.ops.object.select_all(action='DESELECT')
trunk.select_set(True); leaves.select_set(True)
bpy.context.view_layer.objects.active = trunk
bpy.ops.object.join()
trunk.name = 'SM_Beech'; trunk.data.name = 'SM_Beech'
export([trunk], out + '/SM_Beech.glb')

# ---- road pack: named pieces, each centred on its own pivot
d = load(road_src)
wanted = {
    'SM_RoadStraight': ['4in 2.008'],
    'SM_RoadCrossing': ['4in 2.005'],
    'SM_StreetLampA': ['Cylinder'],
    'SM_StreetLampB': ['Cylinder.002'],
    'SM_BusShelter': ['Plane.005'],
    'SM_Railing': ['Plane.004'],
}
done = []
for new, names in wanted.items():
    o = d[names[0]]
    lo, hi = bounds(o)
    ctr = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, 0))
    if new.startswith('SM_StreetLamp') or new in ('SM_BusShelter', 'SM_Railing'):
        ctr.z = lo.z
    o.data.transform(Matrix.Translation(-ctr))
    o.name = new; o.data.name = new
    lo, hi = bounds(o)
    print('PIECE', new, 'size', [round(hi[i] - lo[i], 3) for i in range(3)], 'z', round(lo.z, 3), round(hi.z, 3))
    done.append(o)
export(done, out + '/RoadPieces.glb')
print('EXPORT_OK')

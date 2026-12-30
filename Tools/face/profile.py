import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=r'C:\ohq\unreal\Shahrat\ImportFiles\Mixamo\Father.fbx')
o = bpy.data.objects['Ch01_Body']; W = o.matrix_world; co = [W @ v.co for v in o.data.vertices]
# the middle line of the lower face, following edges near x = 0
mid = sorted([(round(c.z, 4), round(c.y, 4), i) for i, c in enumerate(co) if abs(c.x) < .0012 and c.y < -.02 and 1.53 < c.z < 1.66], reverse=True)
print('MID', len(mid)); [print('M', *m) for m in mid]
# open edges on the head
from collections import Counter
cnt = Counter(k for p in o.data.polygons for k in p.edge_keys)
op = [k for k, n in cnt.items() if n == 1 and co[k[0]].z > 1.55]
print('OPEN', len(op), [tuple(round(x, 3) for x in co[k[0]]) for k in op[:12]])
# lids: ring of vertices round the left eye
for i, c in enumerate(co):
    if .013 < c.x < .049 and 1.630 < c.z < 1.668 and c.y < -.09 and abs(c.x - .030) < .002: print('EYE', i, [round(x, 4) for x in c])

import bpy, sys, mathutils
from collections import defaultdict
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=r'C:\ohq\unreal\Shahrat\ImportFiles\Mixamo\Father.fbx')
for o in bpy.data.objects:
    print('OBJ', o.name, o.type, [round(v, 3) for v in o.dimensions], len(o.data.vertices) if o.type == 'MESH' else '', [m.name for m in o.data.materials] if o.type == 'MESH' else '')
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
hb = arm.matrix_world @ [b for b in arm.data.bones if b.name.endswith('Head')][0].head_local
print('HEAD', [round(v, 3) for v in hb])
for o in [o for o in bpy.data.objects if o.type == 'MESH']:
    me = o.data; W = o.matrix_world; co = [W @ v.co for v in me.vertices]
    adj = defaultdict(list)
    for e in me.edges: a, b = e.vertices; adj[a].append(b); adj[b].append(a)
    seen = set()
    for s in range(len(co)):
        if s in seen: continue
        st = [s]; seen.add(s); part = []
        while st:
            v = st.pop(); part.append(v)
            for n in adj[v]:
                if n not in seen: seen.add(n); st.append(n)
        lo = [min(co[v][k] for v in part) for k in range(3)]; hi = [max(co[v][k] for v in part) for k in range(3)]
        if hi[2] > hb.z - .05: print('PART', o.name, len(part), [round(x, 4) for x in lo], [round(x, 4) for x in hi])
# close renders
sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sc.render.resolution_x = sc.render.resolution_y = 900
sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'TEXTURE'; sc.display.shading.show_cavity = True
cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam; cd.type = 'ORTHO'
def shot(name, frm, at, scale):
    cam.location = frm; cam.rotation_euler = (mathutils.Vector(at) - mathutils.Vector(frm)).to_track_quat('-Z', 'Y').to_euler(); cd.ortho_scale = scale
    sc.render.filepath = r'C:\ohq\unreal\Shahrat\Tools\face\%s.png' % name; bpy.ops.render.render(write_still=True)
c = (hb.x, hb.y, hb.z + .07)
shot('front', (c[0], c[1] - 2, c[2]), c, .24); shot('side', (c[0] + 2, c[1], c[2]), c, .28)

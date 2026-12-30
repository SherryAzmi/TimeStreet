"""Dad has no face bones: work out how his jaw and eyelids move and save it for Unreal (face.json). Run in Blender."""
import bpy, json, math, heapq, mathutils
from collections import defaultdict
HERE = r'C:\ohq\unreal\Shahrat\Tools\face'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=r'C:\ohq\unreal\Shahrat\ImportFiles\Mixamo\Father.fbx')
ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(max(0.0, min(1.0, (v - a) / (b - a))))
for o in bpy.data.objects:
    if o.type == 'ARMATURE': o.data.pose_position = 'REST'
body, lash = bpy.data.objects['Ch01_Body'], bpy.data.objects['Ch01_Eyelashes']
def world(o): return [o.matrix_world @ v.co for v in o.data.vertices]
co = world(body)
adj = defaultdict(list)
for e in body.data.edges:
    a, b = e.vertices; d = (co[a] - co[b]).length; adj[a].append((b, d)); adj[b].append((a, d))
def reach(seed, far=.12):
    dist = {seed: 0.0}; h = [(0.0, seed)]
    while h:
        d, v = heapq.heappop(h)
        if d > dist[v] or d > far: continue
        for n, l in adj[v]:
            if d + l < dist.get(n, 1e9): dist[n] = d + l; heapq.heappush(h, (d + l, n))
    return dist
up, low = reach(8538), reach(8307)          # middle of the upper lip and of the lower lip
MOUTH_Z, CORNER = 1.5835, .0245
HINGE = mathutils.Vector((0, -.012, 1.605))
def jaw(i, c, deg=7.0):
    if c.z < 1.47 or c.z > 1.615 or c.y > -.03 or i not in low: return None
    cheek = 1 - ss(MOUTH_Z - .028, MOUTH_Z + .014, c.z)
    side = ss(.35, 1.0, abs(c.x) / CORNER)
    is_low = 1.0 if low[i] < up.get(i, 1e9) else 0.0
    w = (1 - side) * is_low + side * cheek
    w *= ss(-.035, -.085, c.y) * ss(1.485, 1.53, c.z)       # the neck stays
    if w < .002: return None
    r = mathutils.Matrix.Rotation(math.radians(deg) * w, 3, 'X') @ (c - HINGE) + HINGE
    d = r - c
    # the corners of the mouth come in a little, as they do in speech
    d.x -= math.copysign(.0025, c.x) * math.exp(-((abs(c.x) - CORNER) / .012) ** 2 - ((c.z - MOUTH_Z) / .014) ** 2)
    return d
EY, EZ, EX = -.0938, 1.6489, .0312
def lid_angles(x):
    u = (abs(x) - EX) / .0158
    h = math.sqrt(max(0.0, 1 - u * u)); c = -1.0
    return c + 16.0 * h, c - 21.0 * h, c - 15.0 * h, h
def blink(c, is_lash=False):
    if not (.0135 < abs(c.x) < .049) or c.y > -.093 or not (1.626 < c.z < 1.676): return None
    top, bot, shut, h = lid_angles(c.x)
    if h <= 0: return None
    f, z = -(c.y - EY), c.z - EZ
    th = math.degrees(math.atan2(z, f)); r = math.hypot(f, z)
    if is_lash:
        d = (shut - top) if c.z > 1.6464 else (shut - bot)
    elif th > (top + bot) / 2: d = (shut - top) * (1 - ss(top, top + 24, th))
    else: d = (shut - bot) * (1 - ss(bot - 24, bot, th) * 0 - ss(-bot, -bot + 24, -th))
    if abs(d) < .05: return None
    n = math.radians(th + d); r2 = r + .0006 * min(1.0, abs(d) / 12)
    return mathutils.Vector((0, -(math.cos(n) * r2) + EY - c.y, math.sin(n) * r2 + EZ - c.z))
# the eyeballs are parts of their own: leave them alone
eyeball = set()
for seed in range(len(co)):
    if seed not in eyeball and seed >= 8764 and 1.63 < co[seed].z < 1.668 and .0148 < abs(co[seed].x) < .0456 and co[seed].y < -.0955:
        part, st = {seed}, [seed]
        while st:
            for n, _ in adj[st.pop()]:
                if n not in part: part.add(n); st.append(n)
        if len(part) < 1000: eyeball |= part
print('eyeball verts', len(eyeball))
out = {'Jaw': [], 'Blink': []}
def add(name, c, d): out[name].append([round(v * 100, 4) for v in (c.x, -c.y, c.z, d.x, -d.y, d.z)])   # to Unreal's cm, y flipped
shapes = {}
for o, pts in ((body, co), (lash, world(lash))):
    o.shape_key_add(name='Basis'); inv = o.matrix_world.inverted()
    for name in ('Jaw', 'Blink'):
        k = o.shape_key_add(name=name); shapes[(o.name, name)] = k; k.slider_max = 1
        for i, c in enumerate(pts):
            if o is body and i in eyeball: continue
            d = (jaw(i, c) if o is body else None) if name == 'Jaw' else blink(c, o is lash)
            if d is None: continue
            k.data[i].co = inv @ (c + d); add(name, c, d)
json.dump(out, open(HERE + r'\face.json', 'w')); print('moved', {k: len(v) for k, v in out.items()})
# a dark inside for the mouth, only for the pictures here
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(0, -.098, 1.576)); m = bpy.context.object; m.scale = (.024, .020, .013)
mat = bpy.data.materials.new('dark'); mat.diffuse_color = (.02, .005, .005, 1); m.data.materials.append(mat)
sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sc.render.resolution_x = 600; sc.render.resolution_y = 600
sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'TEXTURE'; sc.display.shading.show_backface_culling = True
cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam; cd.type = 'ORTHO'; cd.ortho_scale = .17
at = mathutils.Vector((0, -.08, 1.612))
for name, j, b, frm in (('rest', 0, 0, (0, -2, 0)), ('jaw', 1, 0, (0, -2, 0)), ('half', .5, .5, (0, -2, 0)), ('blink', 0, 1, (0, -2, 0)), ('jaw_q', 1, 1, (1.3, -1.5, 0))):
    for (on, kn), k in shapes.items(): k.value = j if kn == 'Jaw' else b
    cam.location = at + mathutils.Vector(frm); cam.rotation_euler = (at - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = HERE + r'\t_%s.png' % name; bpy.ops.render.render(write_still=True)
# one sheet
W = 600; names = ['rest', 'half', 'jaw', 'blink', 'jaw_q']; sheet = bpy.data.images.new('s', W * 3, W * 2); px = [0.0] * (W * 3 * W * 2 * 4)
for n, nm in enumerate(names):
    src = list(bpy.data.images.load(HERE + r'\t_%s.png' % nm).pixels); ox, oy = (n % 3) * W, (1 - n // 3) * W
    for y in range(W): a = ((y + oy) * W * 3 + ox) * 4; px[a:a + W * 4] = src[y * W * 4:(y + 1) * W * 4]
sheet.pixels = px; sheet.filepath_raw = HERE + r'\sheet.png'; sheet.file_format = 'PNG'; sheet.save()

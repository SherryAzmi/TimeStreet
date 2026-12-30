"""Mixamo downloads that were not 'In Place' move the hips forward every loop. This removes that drift (keeping the
bounce and sway), and joins the fall and the get-up so there is no jump between them."""
import unreal
D = '/Game/TimeGame/Characters/Mixamo/Anims/AS_'
HIPS = 'Hips'
FPS = 30.0
opts = unreal.AnimPoseEvaluationOptions()
X = unreal.AnimPoseExtensions
LOCAL = unreal.AnimPoseSpaces.LOCAL

def sample(a):
    L = a.get_editor_property('sequence_length')
    n = int(round(L * FPS))
    keys = []
    for i in range(n + 1):
        pose = X.get_anim_pose_at_time(a, min(L, i / FPS), opts)
        t = X.get_bone_pose(pose, HIPS, LOCAL)
        keys.append((unreal.Vector(t.translation.x, t.translation.y, t.translation.z), t.rotation, t.scale3d))
    return keys

def write(a, keys):
    ctrl = a.controller
    ctrl.open_bracket('remove drift')
    ctrl.set_bone_track_keys(HIPS, [k[0] for k in keys], [k[1] for k in keys], [k[2] for k in keys])
    ctrl.close_bracket()
    unreal.EditorAssetLibrary.save_loaded_asset(a)

def drift(keys):
    return (keys[-1][0].x - keys[0][0].x, keys[-1][0].y - keys[0][0].y)

for name in ('Idle', 'Idle2', 'Talk', 'Walk', 'Run'):
    a = unreal.load_asset(D + name)
    if not a: continue
    keys = sample(a)
    dx, dy = drift(keys)
    dist = (dx * dx + dy * dy) ** 0.5
    if dist < 8.0:
        print(name, 'already in place (drift %.1f cm)' % dist); continue
    n = len(keys) - 1
    fixed = []
    for i, (p, r, s) in enumerate(keys):
        f = i / n
        fixed.append((unreal.Vector(p.x - dx * f, p.y - dy * f, p.z), r, s))
    write(a, fixed)
    print(name, 'removed %.0f cm of forward drift per loop' % dist)

fall = unreal.load_asset(D + 'Fall'); up = unreal.load_asset(D + 'GetUp')
if fall and up:
    fk = sample(fall); uk = sample(up)
    end = fk[-1][0]; start = uk[0][0]
    jump = ((end.x - start.x) ** 2 + (end.y - start.y) ** 2) ** 0.5
    if jump < 6.0:
        print('Fall -> GetUp already joined (jump %.1f cm)' % jump)
    else:
        n = len(uk) - 1
        fixed = []
        for i, (p, r, s) in enumerate(uk):
            w = 1.0 - i / n
            fixed.append((unreal.Vector(p.x + (end.x - start.x) * w, p.y + (end.y - start.y) * w, p.z), r, s))
        write(up, fixed)
        print('Fall -> GetUp: closed a %.0f cm jump' % jump)
print('done')

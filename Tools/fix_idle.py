"""Brings the shoulders forward in the Breathing Idle (it pulled them 3-4 cm too far back, like a bad back).
Always starts again from the original download, so running it twice never stacks the edit."""
import unreal, math
exec(open(r'C:\ohq\unreal\Shahrat\Tools\boy_anim.py').read().split('# ---------- tiny quaternion toolkit')[1].split('sk = unreal.load_asset(MESH)')[0].replace('(x, y, z, w)', ''))
exec(open(r'C:\ohq\unreal\Shahrat\Tools\mixamo_lib.py', encoding='utf8').read())
ANIM = DST + '/Anims/AS_Idle'
X = unreal.AnimPoseExtensions; LOCAL = unreal.AnimPoseSpaces.LOCAL; WORLD = unreal.AnimPoseSpaces.WORLD
FPS = 30.0
opts = unreal.AnimPoseEvaluationOptions()

# degrees about each bone's local axis (minus on the spine = forward); the neck cancels the spine so the head stays level
PLAN = {
    'Spine':  ((1, 0, 0), -2.5),
    'Spine1': ((1, 0, 0), -1.5),
    'Spine2': ((1, 0, 0), -1.0),
    'Neck':   ((1, 0, 0), 5.0),
    'LeftShoulder':  ((0, 0, 1), -10.0),
    'RightShoulder': ((0, 0, 1), None),    # sign chosen below so the right arm also moves forward
}

# 1) restore the original download
skeleton = unreal.load_asset(DST + '/Father/Father').get_editor_property('skeleton')
import_fbx(SRC + '/Anim_Idle.fbx', DST + '/Anims', 'AS_Idle', fbx_options(skeleton=skeleton, animation=True))
a = unreal.load_asset(ANIM)
L = a.get_editor_property('sequence_length')
n = int(round(L * FPS))
pose0 = X.get_anim_pose_at_time(a, 0.0, opts)
def loc(pose, b):
    t = X.get_bone_pose(pose, b, LOCAL)
    return ((t.translation.x, t.translation.y, t.translation.z), (t.rotation.x, t.rotation.y, t.rotation.z, t.rotation.w))
hw = X.get_bone_pose(pose0, 'Hips', WORLD)
CH = {'Left': ['Hips', 'Spine', 'Spine1', 'Spine2', 'LeftShoulder', 'LeftArm'], 'Right': ['Hips', 'Spine', 'Spine1', 'Spine2', 'RightShoulder', 'RightArm'],
      'Head': ['Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head']}
def fk(chain, deltas):
    pos = (hw.translation.x, hw.translation.y, hw.translation.z)
    q = (hw.rotation.x, hw.rotation.y, hw.rotation.z, hw.rotation.w)
    for i, b in enumerate(chain):
        if i > 0:
            tp, tq = loc(pose0, b)
            if b in deltas: tq = qmul(tq, axis_angle(*deltas[b]))
            r = rot(q, tp)
            pos = (pos[0] + r[0], pos[1] + r[1], pos[2] + r[2])
            q = qmul(q, tq)
    return pos
hy = hw.translation.y
base = {k: fk(c, {}) for k, c in CH.items()}
fixed = {b: v for b, v in PLAN.items() if v[1] is not None}
without = {b: v for b, v in fixed.items()}
for sign in (-10.0, 10.0):
    t = dict(fixed); t['RightShoulder'] = ((0, 0, 1), sign)
    if fk(CH['Right'], t)[1] - fk(CH['Right'], without)[1] > 0:
        fixed['RightShoulder'] = ((0, 0, 1), sign)
print('plan:', {b: round(v[1], 1) for b, v in fixed.items()})
print('predicted (cm in front of the hips): left shoulder %.1f -> %.1f, right %.1f -> %.1f, head %.1f -> %.1f' % (
    base['Left'][1] - hy, fk(CH['Left'], fixed)[1] - hy, base['Right'][1] - hy, fk(CH['Right'], fixed)[1] - hy,
    base['Head'][1] - hy, fk(CH['Head'], fixed)[1] - hy))

# 2) the same bend on every frame
data = {b: [] for b in fixed}
for i in range(n + 1):
    pose = X.get_anim_pose_at_time(a, min(L, i / FPS), opts)
    for b, (ax, d) in fixed.items():
        t = X.get_bone_pose(pose, b, LOCAL)
        q = qmul((t.rotation.x, t.rotation.y, t.rotation.z, t.rotation.w), axis_angle(ax, d))
        data[b].append((t.translation, unreal.Quat(q[0], q[1], q[2], q[3]), t.scale3d))
ctrl = a.controller
ctrl.open_bracket('shoulders forward')
for b, keys in data.items():
    ctrl.set_bone_track_keys(b, [k[0] for k in keys], [k[1] for k in keys], [k[2] for k in keys])
ctrl.close_bracket()
unreal.EditorAssetLibrary.save_loaded_asset(a)
print('Idle updated:', n + 1, 'frames,', len(data), 'bones')

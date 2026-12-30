import unreal
D = '/Game/TimeGame/Characters/Mixamo/Anims/AS_'
X = unreal.AnimPoseExtensions; W = unreal.AnimPoseSpaces.WORLD
opts = unreal.AnimPoseEvaluationOptions()
BONES = ['Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head', 'LeftShoulder', 'LeftArm', 'LeftForeArm', 'LeftHand', 'RightArm']
def avg_pose(a, n=12):
    L = a.get_editor_property('sequence_length'); acc = {}
    for i in range(n):
        p = X.get_anim_pose_at_time(a, L * i / n, opts)
        for b in BONES:
            t = X.get_bone_pose(p, b, W).translation
            v = acc.setdefault(b, [0, 0, 0]); v[0] += t.x / n; v[1] += t.y / n; v[2] += t.z / n
    return acc
sk = unreal.load_asset('/Game/TimeGame/Characters/Mixamo/Father/Father_Skeleton')
ref = sk.get_reference_pose()
def ref_pose():
    return {b: (lambda t: [t.x, t.y, t.z])(X.get_bone_pose(ref, b, W).translation) for b in BONES}
sets = {'T-pose(ref)': ref_pose()}
for n in ('Idle', 'Idle2', 'Talk', 'Walk'):
    sets[n] = avg_pose(unreal.load_asset(D + n))
print('forward(+Y) distance of each bone from the hips, in cm (negative = behind the hips)')
print('%-12s' % '', ' '.join('%9s' % b[:9] for b in BONES[2:]))
for name, ps in sets.items():
    h = ps['Hips'][1]
    print('%-12s' % name, ' '.join('%9.1f' % (ps[b][1] - h) for b in BONES[2:]))
print('height of shoulders above hips (cm):', {n: round(ps['LeftArm'][2] - ps['Hips'][2], 1) for n, ps in sets.items()})

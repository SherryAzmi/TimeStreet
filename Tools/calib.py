import unreal, math
exec(open(r'C:\ohq\unreal\Shahrat\Tools\boy_anim.py').read().split('# ---------- tiny quaternion toolkit')[1].split('sk = unreal.load_asset(MESH)')[0].replace('(x, y, z, w)', ''))
D = '/Game/TimeGame/Characters/Mixamo/Anims/AS_'
X = unreal.AnimPoseExtensions; L = unreal.AnimPoseSpaces.LOCAL; W = unreal.AnimPoseSpaces.WORLD
a = unreal.load_asset(D + 'Idle')
pose = X.get_anim_pose_at_time(a, 0.0, unreal.AnimPoseEvaluationOptions())
def loc(b):
    t = X.get_bone_pose(pose, b, L); return ((t.translation.x, t.translation.y, t.translation.z), (t.rotation.x, t.rotation.y, t.rotation.z, t.rotation.w))
hw = X.get_bone_pose(pose, 'Hips', W)
CH = {'Left': ['Hips', 'Spine', 'Spine1', 'Spine2', 'LeftShoulder', 'LeftArm'], 'Right': ['Hips', 'Spine', 'Spine1', 'Spine2', 'RightShoulder', 'RightArm'], 'Head': ['Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head']}
def fk(chain, bone=None, axis=(1, 0, 0), deg=0.0):
    pos = (hw.translation.x, hw.translation.y, hw.translation.z); q = (hw.rotation.x, hw.rotation.y, hw.rotation.z, hw.rotation.w)
    for i, b in enumerate(chain):
        if i > 0:
            (tp, tq) = loc(b)
            if b == bone: tq = qmul(tq, axis_angle(axis, deg))
            r = rot(q, tp); pos = (pos[0] + r[0], pos[1] + r[1], pos[2] + r[2]); q = qmul(q, tq)
        elif b == bone:
            q = qmul(q, axis_angle(axis, deg))
    return pos
base = {k: fk(c) for k, c in CH.items()}
print('baseline check: LeftArm y rel hips %.1f (measured earlier -7.1)' % (base['Left'][1] - hw.translation.y))
print('effect of rotating a bone +6 degrees about its local axis (change in cm of LeftArm / RightArm / Head, y = forward, z = up):')
for bone in ('Spine', 'Spine1', 'Spine2', 'LeftShoulder'):
    for name, ax in (('X', (1, 0, 0)), ('Y', (0, 1, 0)), ('Z', (0, 0, 1))):
        out = []
        for k in ('Left', 'Right', 'Head'):
            if bone not in CH[k]: out.append('      -      '); continue
            p = fk(CH[k], bone, ax, 6.0); out.append('y%+5.1f z%+5.1f' % (p[1] - base[k][1], p[2] - base[k][2]))
        print('%-13s axis %s |' % (bone, name), ' | '.join(out))

import unreal
D = '/Game/TimeGame/Characters/Mixamo/Anims/AS_'
X = unreal.AnimPoseExtensions; W = unreal.AnimPoseSpaces.WORLD
opts = unreal.AnimPoseEvaluationOptions()
for nm, ts in (('Fall', (0.0, 1.0, 2.0, 2.2, 2.27)), ('LyingIdle', (0.0, 1.0, 2.0, 3.0, 3.9)), ('GetUp', (0.0, 0.5, 1.5, 2.4))):
    a = unreal.load_asset(D + nm)
    L = a.get_editor_property('sequence_length')
    out = []
    for t in ts:
        p = X.get_anim_pose_at_time(a, min(t, L), opts)
        h = X.get_bone_pose(p, 'Hips', W).translation
        hd = X.get_bone_pose(p, 'Head', W).translation
        out.append('t%.2f hips(%.0f,%.0f,%.0f) head z%.0f' % (t, h.x, h.y, h.z, hd.z))
    print(nm, 'len %.2f |' % L, ' | '.join(out))

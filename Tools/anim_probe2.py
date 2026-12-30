import unreal
D = '/Game/TimeGame/Characters/Mixamo/'
sk = unreal.load_asset(D + 'Father/Father_Skeleton')
pose = sk.get_reference_pose()
names = [str(n) for n in unreal.AnimPoseExtensions.get_bone_names(pose)]
print('bones', len(names), names[:6])
hips = [n for n in names if n.lower().endswith('hips')][0]
print('hips bone', hips)
for nm in ('Idle', 'Walk', 'Run', 'Fall', 'GetUp'):
    a = unreal.load_asset(D + 'Anims/AS_' + nm)
    L = a.get_editor_property('sequence_length')
    print(nm, 'length %.2fs' % L, 'root motion', a.get_editor_property('enable_root_motion'), 'rate scale', a.get_editor_property('rate_scale'))
    def pos(t):
        p = unreal.AnimPoseExtensions.get_bone_pose(unreal.AnimPoseExtensions.get_anim_pose_at_time(a, t, unreal.AnimPoseEvaluationOptions()), hips, unreal.AnimPoseSpaces.WORLD) if False else None
    opts = unreal.AnimPoseEvaluationOptions()
    opts.set_editor_property('evaluation_type', unreal.AnimPoseEvaluationType.ANIM_PRIMARY if hasattr(unreal, 'AnimPoseEvaluationType') else 0) if False else None
    samples = []
    for f in (0.0, 0.25, 0.5, 0.75, 1.0):
        pp = unreal.AnimPoseExtensions.get_anim_pose_at_time(a, L * f, opts)
        t = unreal.AnimPoseExtensions.get_bone_pose(pp, hips, unreal.AnimPoseSpaces.WORLD).translation
        samples.append((round(t.x, 1), round(t.y, 1), round(t.z, 1)))
    print('   hips (x,y,z) at 0/25/50/75/100% of the loop:', samples)

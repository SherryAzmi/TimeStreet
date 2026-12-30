import unreal
X = unreal.AnimPoseExtensions; WS = unreal.AnimPoseSpaces.WORLD
a = unreal.load_asset('/Game/TimeGame/Characters/AnimBase/AS_Kid_Run_Base')
O = unreal.AnimPoseEvaluationOptions(); O.set_editor_property('optional_skeletal_mesh', unreal.load_asset('/Game/Cartoonyoungboy/Mesh/SM_cartoon_young_boy'))
n = unreal.AnimationLibrary.get_num_frames(a)
for i in range(0, n + 1, n // 8):
    q = X.get_anim_pose_at_frame(a, i, O)
    print(i, [(b, [round(v) for v in X.get_bone_pose(q, b, WS).translation.to_tuple()]) for b in ('root', 'pelvis', 'head')])
print('root motion', a.get_editor_property('enable_root_motion'), 'lock', a.get_editor_property('force_root_lock'))

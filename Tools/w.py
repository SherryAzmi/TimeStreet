import unreal
X = unreal.AnimPoseExtensions; WS = unreal.AnimPoseSpaces.WORLD
a = unreal.load_asset('/Game/Cartoonyoungboy/Demo/Animations/AS_MM_Walk_Fwd'); L = a.get_play_length()
g = lambda t: X.get_bone_pose(X.get_anim_pose_at_time(a, t, unreal.AnimPoseEvaluationOptions()), 'pelvis', WS).translation
print('walk raw cm/s', (g(L-.001) - g(0)).to_tuple(), L)
p = X.get_anim_pose_at_time(unreal.load_asset('/Game/Cartoonyoungboy/Demo/Animations/AS_MM_Idle'), 0, unreal.AnimPoseEvaluationOptions())
for b in ('clavicle_l','upperarm_l','lowerarm_l','hand_l','thigh_l','thigh_r','calf_r','foot_r','spine_03','hand_r','index_01_l','index_02_l','index_03_l','thumb_01_l','upperarm_twist_01_l'):
    t = X.get_bone_pose(p, b, WS); l = X.get_bone_pose(p, b, unreal.AnimPoseSpaces.LOCAL); print(b, [round(v,1) for v in t.translation.to_tuple()], 'local', [round(v,1) for v in l.translation.to_tuple()], [round(v,2) for v in (l.rotation.x,l.rotation.y,l.rotation.z,l.rotation.w)])
print([m for m in dir(X) if 'parent' in m or 'chain' in m or 'socket' in m])

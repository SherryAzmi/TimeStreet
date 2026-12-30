import unreal
m = unreal.load_asset('/Game/Fab/Cartoon_Asian_Boy/Asian_Boy/SkeletalMeshes/Asian_Boy')
sk = m.get_editor_property('skeleton')
pose = sk.get_reference_pose()
names = [str(n) for n in unreal.AnimPoseExtensions.get_bone_names(pose)]
print(len(names))
print(names)
for n in ('CC_Base_Hip', 'CC_Base_R_Upperarm', 'CC_Base_R_Forearm', 'CC_Base_R_Hand', 'CC_Base_L_Upperarm', 'CC_Base_L_Hand'):
    if n in names:
        t = unreal.AnimPoseExtensions.get_bone_pose(pose, n, unreal.AnimPoseSpaces.WORLD)
        l = unreal.AnimPoseExtensions.get_bone_pose(pose, n, unreal.AnimPoseSpaces.LOCAL)
        print(n, 'world', [round(v) for v in (t.translation.x, t.translation.y, t.translation.z)], 'local rot', l.rotation)

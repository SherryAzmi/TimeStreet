import unreal
m = unreal.load_asset('/Game/Fab/Cartoon_Asian_Boy/Asian_Boy/SkeletalMeshes/Asian_Boy')
sk = m.get_editor_property('skeleton')
pose = sk.get_reference_pose()
names = [str(n) for n in unreal.AnimPoseExtensions.get_bone_names(pose)]
keep = [n for n in names if any(k in n.lower() for k in ('arm', 'hand', 'shoulder', 'clav', 'spine', 'palm', 'root', 'thumb', 'f_index', 'f_middle')) and 'DEF' not in n and 'MCH' not in n]
print(len(names), keep[:70])
for n in keep[:40]:
    w = unreal.AnimPoseExtensions.get_bone_pose(pose, n, unreal.AnimPoseSpaces.WORLD)
    l = unreal.AnimPoseExtensions.get_bone_pose(pose, n, unreal.AnimPoseSpaces.LOCAL)
    print(n, 'world', [round(v, 1) for v in (w.translation.x, w.translation.y, w.translation.z)], 'localQ', [round(v, 3) for v in (l.rotation.x, l.rotation.y, l.rotation.z, l.rotation.w)])

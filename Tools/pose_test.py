import unreal
m = unreal.load_asset('/Game/Fab/Cartoon_Asian_Boy/Asian_Boy/SkeletalMeshes/Asian_Boy')
sk = m.get_editor_property('skeleton')
pose = sk.get_reference_pose()
X = unreal.AnimPoseExtensions
W = unreal.AnimPoseSpaces.WORLD; L = unreal.AnimPoseSpaces.LOCAL
def tr(p, n, s=W):
    t = X.get_bone_pose(p, n, s); return [round(v, 1) for v in (t.translation.x, t.translation.y, t.translation.z)]
print([a for a in dir(X) if not a.startswith('_')])
print('before hand_l', tr(pose, 'hand_l'), 'forearm', tr(pose, 'forearm_stretch_l'))
t = X.get_bone_pose(pose, 'arm_stretch_l', W)
q = unreal.Quat(); q = unreal.MathLibrary.quat_from_euler(unreal.Vector(0, 0, 0)) if hasattr(unreal.MathLibrary, 'quat_from_euler') else unreal.Quat()
rot = unreal.Rotator(pitch=0, yaw=0, roll=-70).quaternion()
t2 = unreal.Transform(t.translation, (rot * t.rotation.rotator().quaternion()).rotator(), t.scale3d)
X.set_bone_pose(pose, t2, 'arm_stretch_l', W)
print('after hand_l', tr(pose, 'hand_l'), 'forearm', tr(pose, 'forearm_stretch_l'), 'arm', tr(pose, 'arm_stretch_l'))
print('local rot of arm now', X.get_bone_pose(pose, 'arm_stretch_l', L).rotation)

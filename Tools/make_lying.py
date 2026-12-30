"""Builds AS_LyingIdle: the last pose of the Fall animation, held with slow breathing and tiny movements (4 s loop)."""
import unreal, math
exec(open(r'C:\ohq\unreal\Shahrat\Tools\boy_anim.py').read().split('# ---------- tiny quaternion toolkit')[1].split('sk = unreal.load_asset(MESH)')[0].replace('(x, y, z, w)', ''))
D = '/Game/TimeGame/Characters/Mixamo/'
X = unreal.AnimPoseExtensions; LOCAL = unreal.AnimPoseSpaces.LOCAL
opts = unreal.AnimPoseEvaluationOptions()
FPS = 30.0; FRAMES = 120; NK = FRAMES + 1

fall = unreal.load_asset(D + 'Anims/AS_Fall')
skeleton = unreal.load_asset(D + 'Father/Father_Skeleton')
pose = X.get_anim_pose_at_time(fall, fall.get_editor_property('sequence_length'), opts)
names = [str(n) for n in X.get_bone_names(pose)]
base = {}
for b in names:
    t = X.get_bone_pose(pose, b, LOCAL)
    base[b] = (t.translation, (t.rotation.x, t.rotation.y, t.rotation.z, t.rotation.w), t.scale3d)

# bone: [(local axis, degrees, cycles per 4 s, phase)]  - chest rising and falling, a slow head turn, a little hand movement
MOTION = {
    'Spine':  [((1, 0, 0), 2.0, 2, 0.0)],
    'Spine1': [((1, 0, 0), 4.0, 2, 0.2)],
    'Spine2': [((1, 0, 0), 5.0, 2, 0.4), ((0, 1, 0), 2.0, 1, 0.0)],
    'Neck':   [((0, 1, 0), 6.0, 1, 0.3)],
    'Head':   [((0, 1, 0), 11.0, 1, 0.9), ((1, 0, 0), 3.5, 2, 0.2)],
    'LeftArm':  [((1, 0, 0), 3.0, 2, 0.5)],
    'RightArm': [((1, 0, 0), 3.0, 2, 1.0)],
    'LeftHand':  [((0, 0, 1), 9.0, 1, 0.0)],
    'RightHand': [((0, 0, 1), 9.0, 1, 0.5)],
    'LeftLeg':  [((1, 0, 0), 2.0, 1, 0.0)],
    'RightLeg': [((1, 0, 0), 1.5, 1, 0.6)],
}
def rotation_at(b, f):
    q = base[b][1]
    for ax, deg, cyc, ph in MOTION.get(b, []):
        q = qmul(q, axis_angle(ax, deg * math.sin(2 * math.pi * cyc * f / FRAMES + ph)))
    return unreal.Quat(q[0], q[1], q[2], q[3])
def position_at(b, f):
    t = base[b][0]
    if b == 'Hips':       # the whole body rises a few millimetres with each breath
        return unreal.Vector(t.x, t.y, t.z + 1.4 * math.sin(2 * math.pi * 2 * f / FRAMES + 0.2))
    return t

path = D + 'Anims/AS_LyingIdle'
if unreal.EditorAssetLibrary.does_asset_exist(path):
    unreal.EditorAssetLibrary.delete_asset(path)
factory = unreal.AnimSequenceFactory()
factory.set_editor_property('target_skeleton', skeleton)
anim = unreal.AssetToolsHelpers.get_asset_tools().create_asset('AS_LyingIdle', D + 'Anims', unreal.AnimSequence, factory)
ctrl = anim.controller
ctrl.open_bracket('lying and breathing')
ctrl.set_frame_rate(unreal.FrameRate(30, 1))
ctrl.set_number_of_frames(unreal.FrameNumber(FRAMES))
for b in names:
    ctrl.add_bone_curve(b)
    ctrl.set_bone_track_keys(b, [position_at(b, f) for f in range(NK)], [rotation_at(b, f) for f in range(NK)], [base[b][2]] * NK)
ctrl.close_bracket()
unreal.EditorAssetLibrary.save_loaded_asset(anim)
print('AS_LyingIdle built:', len(names), 'bones,', NK, 'frames, length', anim.get_editor_property('sequence_length'))
print('moving bones:', sorted(MOTION))

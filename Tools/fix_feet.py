"""Run ONCE after fix_proportions.py: lowers the hips so the shorter (real) legs touch the ground.
Originals are in Backup/anim_fix/Anims."""
import unreal
D = '/Game/TimeGame/Characters/Mixamo/Anims/AS_'
X = unreal.AnimPoseExtensions
o = unreal.AnimPoseEvaluationOptions()
DOWN = {'Idle': 1.9, 'Idle2': 2.0, 'Talk': 1.8, 'Reach': 2.0, 'PhoneStand': 3.4, 'PhoneWalk': 3.4, 'PhoneTalk': 4.0,
        'PressButton': 4.5, 'PickUp': 4.5, 'GetUp': 1.6, 'HitByCar': 3.5, 'Walk': 0.5}
for n, d in DOWN.items():
    a = unreal.load_asset(D + n)
    L = a.get_play_length()
    frames = unreal.AnimationLibrary.get_num_frames(a)
    P, Q, S = [], [], []
    for i in range(frames + 1):
        t = X.get_bone_pose(X.get_anim_pose_at_time(a, L * i / frames, o), 'Hips', unreal.AnimPoseSpaces.LOCAL)
        P.append(unreal.Vector(t.translation.x, t.translation.y, t.translation.z - d)); Q.append(t.rotation); S.append(t.scale3d)
    c = a.controller
    c.open_bracket('feet on ground')
    c.set_bone_track_keys('Hips', P, Q, S)
    c.close_bracket()
    print(n, frames, unreal.EditorAssetLibrary.save_loaded_asset(a, False))

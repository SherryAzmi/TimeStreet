"""AS_PhoneStandTalk: the normal walk with the phone arm and head taken from the phone call animation."""
import unreal
D = '/Game/TimeGame/Characters/Mixamo/Anims/'
X = unreal.AnimPoseExtensions; o = unreal.AnimPoseEvaluationOptions(); LOCAL = unreal.AnimPoseSpaces.LOCAL
talk = unreal.load_asset(D + 'AS_PhoneTalk')
def up(t):
    p = X.get_anim_pose_at_time(talk, t, o)
    return {s: X.get_bone_pose(p, s + 'Hand', unreal.AnimPoseSpaces.WORLD).translation.z for s in ('Left', 'Right')}
times = [3.0 + i * 0.5 for i in range(34)]
best = max(times, key=lambda t: up(t)['Right'])
print('hand heights', best, up(best))
pose = X.get_anim_pose_at_time(talk, best, o)
path = D + 'AS_PhoneStandTalk'
if not unreal.EditorAssetLibrary.does_asset_exist(path): unreal.EditorAssetLibrary.duplicate_asset(D + 'AS_Idle', path)
a = unreal.load_asset(path); walk = unreal.load_asset(D + 'AS_Idle')
frames = unreal.AnimationLibrary.get_num_frames(walk); L = walk.get_play_length()
bones = [str(b) for b in X.get_bone_names(pose)]
arm = [b for b in bones if b.startswith('Right') and any(k in b for k in ('Shoulder', 'Arm', 'Hand'))] + ['Neck', 'Head']
c = a.controller; c.open_bracket('phone call walk')
for b in arm:
    t = X.get_bone_pose(pose, b, LOCAL)
    w = [X.get_bone_pose(X.get_anim_pose_at_time(walk, L * i / frames, o), b, LOCAL) for i in range(frames + 1)]
    c.set_bone_track_keys(b, [k.translation for k in w], [t.rotation] * (frames + 1), [k.scale3d for k in w])
c.close_bracket()
print('saved', unreal.EditorAssetLibrary.save_loaded_asset(a, False), len(arm))

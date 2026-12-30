"""Compare each animation's bone lengths and back/leg angles with the father's own bind pose."""
import unreal, math
D = '/Game/TimeGame/Characters/Mixamo/'
X = unreal.AnimPoseExtensions
o = unreal.AnimPoseEvaluationOptions()
mesh = unreal.load_asset(D + 'Father/Father')
BONES = ['Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head', 'LeftShoulder', 'LeftArm', 'LeftUpLeg', 'LeftLeg', 'LeftFoot']
def p(pose, b, sp=unreal.AnimPoseSpaces.WORLD):
    t = X.get_bone_pose(pose, b, sp).translation
    return (t.x, t.y, t.z)
ref = X.get_anim_pose_at_time(unreal.load_asset(D + 'Anims/AS_Idle'), 0, o)
def lengths(pose, ref_pose=False):
    out = {}
    for b in BONES[1:]:
        t = (X.get_ref_bone_pose if ref_pose else X.get_bone_pose)(pose, b, unreal.AnimPoseSpaces.LOCAL).translation
        out[b] = math.sqrt(t.x**2 + t.y**2 + t.z**2)
    return out
print('BIND lengths', {b: round(v, 1) for b, v in lengths(ref, True).items()})
def lean(pose, a, b):    # degrees forward (+Y) from straight up
    u, v = p(pose, a), p(pose, b)
    return math.degrees(math.atan2(v[1] - u[1], v[2] - u[2]))
def line(tag, pose, get=p):
    s = '%-12s' % tag
    for a, b in (('Hips', 'Spine2'), ('Spine2', 'Neck'), ('Neck', 'Head'), ('LeftUpLeg', 'LeftLeg'), ('LeftLeg', 'LeftFoot')):
        s += ' %s>%s %5.1f' % (a, b, lean(pose, a, b))
    print(s)
class R: pass
def rp(b):
    t = X.get_ref_bone_pose(ref, b, unreal.AnimPoseSpaces.WORLD).translation
    return (t.x, t.y, t.z)
for a, b in (('Hips', 'Spine2'), ('Spine2', 'Neck'), ('Neck', 'Head'), ('LeftUpLeg', 'LeftLeg'), ('LeftLeg', 'LeftFoot')):
    u, v = rp(a), rp(b)
    print('BIND %s>%s %.1f' % (a, b, math.degrees(math.atan2(v[1] - u[1], v[2] - u[2]))))
for n in ['Idle', 'Idle2', 'Talk', 'Walk', 'Run', 'Reach', 'PhoneStand', 'PhoneWalk', 'PhoneTalk', 'PressButton']:
    a = unreal.load_asset(D + 'Anims/AS_' + n)
    pose = X.get_anim_pose_at_time(a, a.get_play_length() * 0.35, o)
    line(n, pose)
    L = lengths(pose)
    print('   len', {b: round(v, 1) for b, v in L.items()})

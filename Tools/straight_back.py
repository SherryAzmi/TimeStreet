"""Ease the arch out of Dad's back in the standing and walking anims. Head, arms and legs keep their pose. Rerunnable."""
import unreal, math
X = unreal.AnimPoseExtensions; WS = unreal.AnimPoseSpaces.WORLD; LS = unreal.AnimPoseSpaces.LOCAL
EAL = unreal.EditorAssetLibrary; DIR = '/Game/TimeGame/Characters/Mixamo/Anims/'
O = unreal.AnimPoseEvaluationOptions(); O.set_editor_property('optional_skeletal_mesh', unreal.load_asset('/Game/TimeGame/Characters/Mixamo/Father/Father'))
def qm(a, b): return (a[3]*b[0]+a[0]*b[3]+a[1]*b[2]-a[2]*b[1], a[3]*b[1]-a[0]*b[2]+a[1]*b[3]+a[2]*b[0], a[3]*b[2]+a[0]*b[1]-a[1]*b[0]+a[2]*b[3], a[3]*b[3]-a[0]*b[0]-a[1]*b[1]-a[2]*b[2])
qi = lambda q: (-q[0], -q[1], -q[2], q[3])
Q = lambda t: (t.rotation.x, t.rotation.y, t.rotation.z, t.rotation.w)
CH = ['Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head']
KEEP = {'LeftUpLeg': 'Hips', 'RightUpLeg': 'Hips', 'LeftShoulder': 'Spine2', 'RightShoulder': 'Spine2', 'Head': 'Neck'}
# degrees each piece leans forward of straight up: a soft natural curve, neither arched nor a pole
for name, neck in (('AS_Idle', 13), ('AS_Walk', 15), ('AS_PhoneStandTalk', 17), ('AS_PhoneWalkTalk', 17), ('AS_PhoneTalk', 18)):
    want = [-2.0, -2.0, -1.0, 0.0, neck]
    a = unreal.load_asset(DIR + name); N = unreal.AnimationLibrary.get_num_frames(a) + 1
    poses = [X.get_anim_pose_at_frame(a, i, O) for i in range(N)]
    def lean(q, i):
        d = X.get_bone_pose(q, CH[i + 1], WS).translation - X.get_bone_pose(q, CH[i], WS).translation
        return math.degrees(math.atan2(d.y, d.z))
    mean = [sum(lean(q, i) for q in poses) / N for i in range(5)]
    keys = {}
    for q in poses:
        old = {b: Q(X.get_bone_pose(q, b, WS)) for b in set(CH) | set(KEEP)}
        new = dict(old)
        for i, b in enumerate(CH[:5]):
            h = -math.radians(want[i] - mean[i]) / 2
            new[b] = qm((math.sin(h), 0, 0, math.cos(h)), old[b])
        parents = {CH[i]: CH[i - 1] for i in range(1, 5)}; parents.update(KEEP)
        for b in CH + [k for k in KEEP if k != 'Head']:
            t = X.get_bone_pose(q, b, LS)
            if b == 'Hips': local = qm(Q(t), qm(qi(old[b]), new[b]))
            else: local = qm(qi(new[parents[b]]), new[b])
            if b.endswith('Shoulder'):
                side = 1 if b.startswith('Left') else -1; arm = b.replace('Shoulder', 'Arm')
                d = X.get_bone_pose(q, arm, WS).translation - X.get_bone_pose(q, b, WS).translation
                h = side * (math.radians(1) - math.atan2(d.y, abs(d.x))) / 2
                turned = qm((0, 0, math.sin(h), math.cos(h)), old[b])
                local = qm(qi(new[parents[b]]), turned)
                ka = keys.setdefault(arm, ([], [])); ka[0].append(X.get_bone_pose(q, arm, LS).translation)
                ka[1].append(unreal.Quat(*qm(qi(turned), Q(X.get_bone_pose(q, arm, WS)))))
            k = keys.setdefault(b, ([], [])); k[0].append(t.translation); k[1].append(unreal.Quat(*local))
    c = a.controller; c.open_bracket('back')
    for b, (t, r) in keys.items(): c.set_bone_track_keys(b, t, r, [unreal.Vector(1, 1, 1)] * N)
    c.close_bracket(); EAL.save_loaded_asset(a)
    q = X.get_anim_pose_at_frame(a, 0, O)
    print(name, 'before', [round(v) for v in mean], 'now', [round(lean(q, i)) for i in range(5)])

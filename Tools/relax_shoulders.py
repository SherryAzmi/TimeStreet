"""Lower Dad's shrugged shoulders and bring the elbows in. Rerunnable (only changes what is still too high or wide)."""
import unreal, math
X = unreal.AnimPoseExtensions; WS = unreal.AnimPoseSpaces.WORLD; LS = unreal.AnimPoseSpaces.LOCAL
EAL = unreal.EditorAssetLibrary; DIR = '/Game/TimeGame/Characters/Mixamo/Anims/'
mesh = unreal.load_asset('/Game/TimeGame/Characters/Mixamo/Father/Father')
O = unreal.AnimPoseEvaluationOptions(); O.set_editor_property('optional_skeletal_mesh', mesh)
def qm(a, b): return (a[3]*b[0]+a[0]*b[3]+a[1]*b[2]-a[2]*b[1], a[3]*b[1]-a[0]*b[2]+a[1]*b[3]+a[2]*b[0], a[3]*b[2]+a[0]*b[1]-a[1]*b[0]+a[2]*b[3], a[3]*b[3]-a[0]*b[0]-a[1]*b[1]-a[2]*b[2])
qi = lambda q: (-q[0], -q[1], -q[2], q[3])
Q = lambda t: (t.rotation.x, t.rotation.y, t.rotation.z, t.rotation.w)
ry = lambda a: (0.0, math.sin(a / 2), 0.0, math.cos(a / 2))
for name in ('AS_Idle', 'AS_Walk', 'AS_PhoneTalk', 'AS_PhoneStandTalk', 'AS_PhoneWalkTalk'):
    if not EAL.does_asset_exist(DIR + name): print('missing', name); continue
    a = unreal.load_asset(DIR + name); N = unreal.AnimationLibrary.get_num_frames(a) + 1
    keys = {}; before = after = None
    for i in range(N):
        q = X.get_anim_pose_at_frame(a, i, O)
        for side, s in (('Left', 1), ('Right', -1)):
            sh, arm, fore = side + 'Shoulder', side + 'Arm', side + 'ForeArm'
            w = {b: X.get_bone_pose(q, b, WS) for b in (sh, arm, fore)}; l = {b: X.get_bone_pose(q, b, LS) for b in (sh, arm)}
            c = w[arm].translation - w[sh].translation
            slope = math.atan2(c.z, s * c.x); want = math.radians(-20)
            drop = max(0.0, slope - want)
            u = w[fore].translation - w[arm].translation
            out = math.atan2(s * u.x, -u.z)
            # an arm held up (phone) is left where it is
            tuck = max(0.0, out - math.radians(7)) if 0 < out < math.radians(40) else 0.0
            parent = qm(Q(w[sh]), qi(Q(l[sh])))
            clav = qm(ry(s * drop), Q(w[sh]))
            upper = qm(ry(s * tuck), Q(w[arm]))
            for b, r in ((sh, qm(qi(parent), clav)), (arm, qm(qi(clav), upper))):
                k = keys.setdefault(b, ([], [])); k[0].append(l[b].translation); k[1].append(unreal.Quat(*r))
            if i == 0 and s == 1: before = (round(math.degrees(slope)), round(math.degrees(out)))
    c = a.controller; c.open_bracket('relax')
    for b, (t, r) in keys.items(): c.set_bone_track_keys(b, t, r, [unreal.Vector(1, 1, 1)] * N)
    c.close_bracket(); EAL.save_loaded_asset(a)
    q = X.get_anim_pose_at_frame(a, 0, O); p = lambda b: X.get_bone_pose(q, b, WS).translation
    c1 = p('LeftArm') - p('LeftShoulder'); u = p('LeftForeArm') - p('LeftArm')
    print(name, 'shoulder slope/elbow out', before, '->', (round(math.degrees(math.atan2(c1.z, c1.x))), round(math.degrees(math.atan2(u.x, -u.z)))))

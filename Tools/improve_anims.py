"""Animation polish layered on the existing clips: breathing, weight shift, hip/shoulder counter-turn,
arms that trail, a head that leads. Always built from a saved copy (AnimBase), so it is safe to rerun."""
import unreal, math
X = unreal.AnimPoseExtensions; WS = unreal.AnimPoseSpaces.WORLD; LS = unreal.AnimPoseSpaces.LOCAL
EAL = unreal.EditorAssetLibrary
MIX = '/Game/TimeGame/Characters/Mixamo/Anims/'; KID = '/Game/TimeGame/Characters/Kid/'; BASE = '/Game/TimeGame/Characters/AnimBase/'
DAD_MESH = unreal.load_asset('/Game/TimeGame/Characters/Mixamo/Father/Father')
KID_MESH = unreal.load_asset('/Game/Cartoonyoungboy/Mesh/SM_cartoon_young_boy')

def qm(a, b): return (a[3]*b[0]+a[0]*b[3]+a[1]*b[2]-a[2]*b[1], a[3]*b[1]-a[0]*b[2]+a[1]*b[3]+a[2]*b[0], a[3]*b[2]+a[0]*b[1]-a[1]*b[0]+a[2]*b[3], a[3]*b[3]-a[0]*b[0]-a[1]*b[1]-a[2]*b[2])
qi = lambda q: (-q[0], -q[1], -q[2], q[3])
qr = lambda q, v: qm(qm(q, (v[0], v[1], v[2], 0)), qi(q))[:3]
Q = lambda t: (t.rotation.x, t.rotation.y, t.rotation.z, t.rotation.w)
def axis(i, deg):
    h = math.radians(deg) / 2; v = [0, 0, 0, math.cos(h)]; v[i] = math.sin(h); return tuple(v)
def turn(yaw=0.0, roll=0.0, pitch=0.0): return qm(axis(2, yaw), qm(axis(1, roll), axis(0, pitch)))
IDQ = (0, 0, 0, 1)

MIXAMO = dict(hips='Hips', spine=['Spine', 'Spine1', 'Spine2'], neck='Neck', head='Head',
              sh=['LeftShoulder', 'RightShoulder'], arm=['LeftArm', 'RightArm'], fore=['LeftForeArm', 'RightForeArm'], hand=['LeftHand', 'RightHand'],
              thigh=['LeftUpLeg', 'RightUpLeg'], calf=['LeftLeg', 'RightLeg'], foot=['LeftFoot', 'RightFoot'])
MANNY = dict(hips='pelvis', spine=['spine_01', 'spine_03', 'spine_05'], neck='neck_01', head='head',
             sh=['clavicle_l', 'clavicle_r'], arm=['upperarm_l', 'upperarm_r'], fore=['lowerarm_l', 'lowerarm_r'], hand=['hand_l', 'hand_r'],
             thigh=['thigh_l', 'thigh_r'], calf=['calf_l', 'calf_r'], foot=['foot_l', 'foot_r'])

def polish(folder, name, rig, mesh, kind, arms=True):
    path, base = folder + name, BASE + name + '_Base'
    if not EAL.does_asset_exist(path): print('missing', name); return
    if not EAL.does_asset_exist(base):
        EAL.duplicate_asset(path, base); EAL.save_asset(base)
    src, a = unreal.load_asset(base), unreal.load_asset(path)
    O = unreal.AnimPoseEvaluationOptions(); O.set_editor_property('optional_skeletal_mesh', mesh)
    frames = unreal.AnimationLibrary.get_num_frames(src); N = frames + 1; L = src.get_play_length(); fps = frames / L
    poses = [X.get_anim_pose_at_frame(src, i, O) for i in range(N)]
    loop = kind in ('idle', 'walk', 'run', 'sit', 'talk')
    H, hips_t = rig['hips'], None
    pos = lambda i, b: X.get_bone_pose(poses[i], b, WS).translation
    # walking and running: the legs themselves say where in the step we are
    stride = [pos(i, rig['foot'][0]).y - pos(i, rig['foot'][1]).y for i in range(N)]
    amp = max(1.0, max(abs(s) for s in stride)); stride = [s / amp for s in stride]
    def at(seq, f):
        if loop: f = f % frames
        f = min(max(f, 0.0), float(frames)); i = int(f); j = min(i + 1, frames)
        return seq[i] + (seq[j] - seq[i]) * (f - i)
    breaths = max(1, round(L / 3.8)); shifts = max(1, round(L / 9.0))
    wave = lambda i, n, ph=0.0: math.sin(2 * math.pi * (n * i / frames - ph))
    leg = pos(0, rig['thigh'][0]).z - pos(0, rig['foot'][0]).z
    chain = [H] + rig['spine'] + [rig['neck'], rig['head']]
    bones = list(chain)
    for k in ('sh', 'arm', 'fore', 'hand', 'thigh', 'calf', 'foot'): bones += rig[k]
    parent = {chain[i]: chain[i - 1] for i in range(1, len(chain))}
    for s in (0, 1):
        parent[rig['sh'][s]] = rig['spine'][-1]; parent[rig['arm'][s]] = rig['sh'][s]; parent[rig['fore'][s]] = rig['arm'][s]; parent[rig['hand'][s]] = rig['fore'][s]
        parent[rig['thigh'][s]] = H; parent[rig['calf'][s]] = rig['thigh'][s]; parent[rig['foot'][s]] = rig['calf'][s]
    # parts that follow through (frames late) and the head that goes first (frames early)
    lag = {}
    if kind not in ('talk', 'sit'):
        lag[rig['head']] = -2.0 if not loop else 0.0
        if arms:
            for s in (0, 1): lag[rig['fore'][s]] = 1.5; lag[rig['hand'][s]] = 2.5
    keys = {b: ([], []) for b in bones}
    for i in range(N):
        d = {}; shift = 0.0; lift = 0.0
        sp = rig['spine']
        if kind in ('idle', 'talk', 'sit'):
            b = wave(i, breaths); late = wave(i, breaths, 0.12)
            d[sp[1]] = turn(pitch=0.8 * b); d[sp[2]] = turn(pitch=1.1 * b)
            d[rig['sh'][0]] = turn(roll=-0.9 * late); d[rig['sh'][1]] = turn(roll=0.9 * late)
            d[rig['neck']] = turn(pitch=-0.9 * late)          # the head stays level while the chest moves
            look = wave(i, shifts, 0.3)
            d[rig['head']] = turn(yaw=3.0 * look, pitch=(2.2 * wave(i, breaths * 2, 0.2) if kind == 'talk' else 0.6 * late))
        if kind in ('idle', 'talk'):
            w = wave(i, shifts); shift = 2.2 * w                # weight goes from one leg to the other
            d[H] = turn(roll=-1.6 * w, yaw=1.0 * wave(i, shifts, 0.25))
            d[sp[0]] = turn(roll=1.9 * w)                       # the back answers the hips
        if kind == 'sit':                                       # a child on a bench swings the legs
            for s in (0, 1):
                swing = wave(i, max(1, round(L / 1.5)), 0.5 * s)
                d[rig['calf'][s]] = turn(pitch=13.0 * max(-0.4, swing))
            d[rig['head']] = turn(yaw=3.0 * wave(i, shifts, 0.3), roll=3.5 * wave(i, shifts, 0.05))
        if kind in ('walk', 'run'):
            s, later = at(stride, i), at(stride, i - 2.0)
            move = (at(stride, i + 1) - at(stride, i - 1))
            big = 1.0 if kind == 'walk' else 1.4
            shift = max(-1.0, min(1.0, -move * 3.0)) * (1.4 if kind == 'walk' else 0.6)   # over the standing foot
            lift = 0.0
            d[H] = turn(yaw=4.0 * big * s, roll=1.8 * max(-1.0, min(1.0, move * 3.0)))
            d[sp[0]] = turn(yaw=-3.0 * big * s, roll=-1.8 * max(-1.0, min(1.0, move * 3.0)))
            d[sp[2]] = turn(yaw=-4.5 * big * later)             # shoulders turn against the hips, a moment later
            d[rig['neck']] = turn(yaw=3.5 * big * later)        # eyes stay ahead
            d[rig['head']] = turn(pitch=0.9 * math.cos(math.pi * s))
        # hips shift sideways; thighs lean back and feet turn so the shoes stay where they were
        lean = math.degrees(math.atan2(shift, leg))
        if kind in ('walk', 'run'):
            for s_ in (0, 1): d[rig['thigh'][s_]] = qi(d[H])      # the hips turn, the legs keep their line
        if kind in ('idle', 'talk'):
            base_h = d.get(H, IDQ)
            for s in (0, 1):
                d[rig['thigh'][s]] = qm(qi(base_h), turn(roll=lean))   # the hips' tilt does not reach the legs
                d[rig['foot'][s]] = turn(roll=-lean)
        acc = {}
        for bn in bones:
            par = parent.get(bn)
            A = acc.get(par, IDQ)
            acc[bn] = qm(d.get(bn, IDQ), A)
            f = i - lag.get(bn, 0.0)
            f = f % frames if loop else min(max(f, 0.0), float(frames))
            j = int(f)
            here = X.get_bone_pose(poses[j], bn, LS)
            local, P = Q(here), qm(Q(X.get_bone_pose(poses[i], bn, WS)), qi(Q(X.get_bone_pose(poses[i], bn, LS))))
            if j < frames and f > j:
                nxt = Q(X.get_bone_pose(poses[j + 1], bn, LS))
                if sum(x * y for x, y in zip(local, nxt)) < 0: nxt = tuple(-x for x in nxt)
                mix = tuple(x + (y - x) * (f - j) for x, y in zip(local, nxt)); m = math.sqrt(sum(x * x for x in mix)); local = tuple(x / m for x in mix)
            # the offset is given in body space; bring it into this bone's parent space
            if bn in d:
                world = qm(P, local)
                new = qm(qm(acc[bn], world), IDQ)
                local = qm(qi(qm(A, P)), new)
            t = X.get_bone_pose(poses[i], bn, LS).translation
            if bn == H and (shift or lift):
                off = qr(qi(P), (shift, 0.0, lift)); t = unreal.Vector(t.x + off[0], t.y + off[1], t.z + off[2])
            keys[bn][0].append(t); keys[bn][1].append(unreal.Quat(*local))
    have = [str(x) for x in unreal.AnimationLibrary.get_animation_track_names(a)]
    c = a.controller; c.open_bracket('polish')
    for bn, (t, r) in keys.items():
        if bn not in have: c.add_bone_curve(bn)
        c.set_bone_track_keys(bn, t, r, [unreal.Vector(1, 1, 1)] * N)
    c.close_bracket(); EAL.save_loaded_asset(a)
    # check: how far the feet moved from where they were, and the jump at the loop seam
    q0, q1 = X.get_anim_pose_at_frame(a, 0, O), X.get_anim_pose_at_frame(a, frames, O)
    slide = max((X.get_bone_pose(X.get_anim_pose_at_frame(a, i, O), rig['foot'][s], WS).translation - pos(i, rig['foot'][s])).length() for i in range(0, N, max(1, N // 12)) for s in (0, 1))
    seam = max((X.get_bone_pose(q0, b, WS).translation - X.get_bone_pose(q1, b, WS).translation).length() for b in (rig['head'], rig['hand'][0], rig['hand'][1]))
    print(name, kind, 'feet moved %.1f' % slide, 'seam %.1f' % seam if loop else '')

for n in ('AS_Idle', 'AS_Idle2', 'AS_PhoneStand'): polish(MIX, n, MIXAMO, DAD_MESH, 'idle')
for n in ('AS_PhoneStandTalk', 'AS_PhoneTalk', 'AS_Talk'): polish(MIX, n, MIXAMO, DAD_MESH, 'talk')
polish(MIX, 'AS_Walk', MIXAMO, DAD_MESH, 'walk')
for n in ('AS_PhoneWalk', 'AS_PhoneWalkTalk'): polish(MIX, n, MIXAMO, DAD_MESH, 'walk', arms=False)
for n in ('AS_Run', 'AS_RunReach'): polish(MIX, n, MIXAMO, DAD_MESH, 'run', arms=(n == 'AS_Run'))
for n in ('AS_BendPick', 'AS_PickUp', 'AS_PressButton', 'AS_Reach'): polish(MIX, n, MIXAMO, DAD_MESH, 'once')
polish(KID, 'AS_Kid_Hold', MANNY, KID_MESH, 'idle', arms=False)
polish(KID, 'AS_Kid_Walk', MANNY, KID_MESH, 'walk', arms=False)
polish(KID, 'AS_Kid_Run', MANNY, KID_MESH, 'run', arms=False)
polish(KID, 'AS_Kid_Sit', MANNY, KID_MESH, 'sit', arms=False)

"""The boy's walk in the first memory: clean leg steps (heel, toe, straight knee) over the old upper body. Run after kid_poses.py."""
import unreal, math
X = unreal.AnimPoseExtensions; WS = unreal.AnimPoseSpaces.WORLD; LS = unreal.AnimPoseSpaces.LOCAL
SRC = '/Game/Cartoonyoungboy/Demo/Animations/AS_MM_'; OUT = '/Game/TimeGame/Characters/Kid'; EAL = unreal.EditorAssetLibrary; O = unreal.AnimPoseEvaluationOptions(); O.set_editor_property('optional_skeletal_mesh', unreal.load_asset('/Game/Cartoonyoungboy/Mesh/SM_cartoon_young_boy'))
V = unreal.Vector
def qm(a, b): return (a[3]*b[0]+a[0]*b[3]+a[1]*b[2]-a[2]*b[1], a[3]*b[1]-a[0]*b[2]+a[1]*b[3]+a[2]*b[0], a[3]*b[2]+a[0]*b[1]-a[1]*b[0]+a[2]*b[3], a[3]*b[3]-a[0]*b[0]-a[1]*b[1]-a[2]*b[2])
def qi(q): return (-q[0], -q[1], -q[2], q[3])
def qr(q, v): return qm(qm(q, (v[0], v[1], v[2], 0)), qi(q))[:3]
def T(t): return (t.rotation.x, t.rotation.y, t.rotation.z, t.rotation.w)
def P(t): return t.translation.to_tuple()
add = lambda a, b: tuple(x + y for x, y in zip(a, b)); sub = lambda a, b: tuple(x - y for x, y in zip(a, b)); mul = lambda a, s: tuple(x * s for x in a)
dot = lambda a, b: sum(x * y for x, y in zip(a, b)); ln = lambda a: math.sqrt(dot(a, a)); nrm = lambda a: mul(a, 1 / ln(a))
cross = lambda a, b: (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def fromto(a, b):
    a, b = nrm(a), nrm(b); c = cross(a, b); q = (*c, 1 + dot(a, b)); n = math.sqrt(sum(x*x for x in q)); return tuple(x / n for x in q)
idle = X.get_anim_pose_at_time(unreal.load_asset(SRC + 'Idle'), 0.0, O)
w = lambda b: X.get_bone_pose(idle, b, WS); l = lambda b: X.get_bone_pose(idle, b, LS)
def aim(parent_rot, bone, child, d):
    """local rotation of bone so that its child lies in direction d; also returns its new world rotation"""
    pre = qm(parent_rot, T(l(bone))); cur = qr(pre, P(l(child))); rot = qm(fromto(cur, d), pre); return qm(qi(parent_rot), rot), rot
def arm(s, shoulder, clav_rot, hand, pole):
    a, b = ln(P(l('lowerarm_' + s))), ln(P(l('hand_' + s))); d = sub(hand, shoulder); D = min(ln(d), a + b - .5); u = nrm(d)
    pl = nrm(sub(pole, mul(u, dot(pole, u)))); x = (a*a - b*b + D*D) / (2 * D); h = math.sqrt(max(a*a - x*x, 0))
NAME = OUT + '/AS_Kid_Walk'
a = unreal.load_asset(NAME); N = unreal.AnimationLibrary.get_num_frames(a) + 1; c = a.controller; L = a.get_play_length()
CYCLES = max(1, round(L / 0.60)); T_c = L / CYCLES
SPEED = 100 / 0.6          # game speed 100, body drawn at 0.6
STANCE = 0.6; E = SPEED * T_c * STANCE / 2
root = w('root'); rr = T(root); rp = P(root); pr = T(w('pelvis')); p0 = P(w('pelvis'))
legs = {}
for s in 'lr':
    hip, knee, foot = (P(w(b + s)) for b in ('thigh_', 'calf_', 'foot_'))
    legs[s] = (sub(hip, p0), foot, ln(P(l('calf_' + s))), ln(P(l('foot_' + s))), T(w('foot_' + s)))
off, foot0, a_len, b_len, _ = legs['l']
reach = (a_len + b_len) * .995
# hips low enough that neither leg has to stretch past straight
hip_z = foot0[2] + reach - off[2]
names = ['thigh_l', 'calf_l', 'foot_l', 'thigh_r', 'calf_r', 'foot_r']
heights = []
keys = {b: [] for b in names}; pel = []
def rx(deg): h = math.radians(deg) / 2; return (math.sin(h), 0, 0, math.cos(h))
smooth = lambda x: x * x * (3 - 2 * x)
for i in range(N):
    t = i / (N - 1) * CYCLES
    high = []
    for s, shift in (('l', 0.0), ('r', 0.5)):
        ph = (t + shift) % 1.0
        if ph < STANCE + .04:
            off, foot0 = legs[s][0], legs[s][1]; y = E - 2 * E * min(ph / STANCE, 1.0)
            high.append(foot0[2] - off[2] + math.sqrt(reach**2 - y * y - 4**2))
    heights.append(min(high))
sm = [sum(heights[(i + k) % (N - 1)] for k in range(-3, 4)) / 7 for i in range(N)]
for i in range(N):
    t = i / (N - 1) * CYCLES
    pz = min(sm[i], heights[i] + .8)
    pelvis = (p0[0], p0[1], pz); pel.append(V(*qr(qi(rr), sub(pelvis, rp))))
    for s, shift in (('l', 0.0), ('r', 0.5)):
        off, foot0, a_len, b_len, frot = legs[s]; ph = (t + shift) % 1.0
        if ph < STANCE:
            u = ph / STANCE; y = E - 2 * E * u; lift = 0.0
            pitch = 12 * max(0, 1 - u / .15) - 25 * max(0, (u - .7) / .3)
        else:
            u = (ph - STANCE) / (1 - STANCE); y = -E + 2 * E * smooth(u); lift = 14 * math.sin(math.pi * u)
            pitch = -25 + 37 * smooth(u)
        hip = add(pelvis, off)
        goal = (p0[0] + off[0] + (4 if s == 'l' else -4), p0[1] + off[1] + y, foot0[2] + lift + 9 * max(0, -pitch) / 25)   # toe stays down as the heel lifts
        d = sub(goal, hip); D = min(ln(d), a_len + b_len - .3); u_ = nrm(d)
        pole = nrm(sub((0, 1, 0), mul(u_, u_[1]))); x = (a_len**2 - b_len**2 + D * D) / (2 * D); h = math.sqrt(max(a_len**2 - x * x, 0))
        kneep = add(hip, add(mul(u_, x), mul(pole, h))); ankle = add(hip, mul(u_, D))
        q1, r1 = aim(pr, 'thigh_' + s, 'calf_' + s, sub(kneep, hip)); q2, r2 = aim(r1, 'calf_' + s, 'foot_' + s, sub(ankle, kneep))
        keys['thigh_' + s].append(q1); keys['calf_' + s].append(q2); keys['foot_' + s].append(qm(qi(r2), qm(rx(pitch), frot)))
have = [str(x) for x in unreal.AnimationLibrary.get_animation_track_names(a)]
one = [V(1, 1, 1)] * N
c.open_bracket('walk')
for b in names:
    if b not in have: c.add_bone_curve(b)
    c.set_bone_track_keys(b, [l(b).translation] * N, [unreal.Quat(*q) for q in keys[b]], one)
if 'pelvis' not in have: c.add_bone_curve('pelvis')
c.set_bone_track_keys('pelvis', pel, [unreal.Quat(*qm(qi(rr), pr))] * N, one)
c.close_bracket(); EAL.save_loaded_asset(a)
for i in range(8):
    q = X.get_anim_pose_at_time(a, T_c * i / 8, O); g = lambda b: P(X.get_bone_pose(q, b, WS))
    out = []
    for s in 'lr':
        h, k, f = g('thigh_' + s), g('calf_' + s), g('foot_' + s)
        out.append((s, 'bend', round(math.degrees(math.acos(min(1, dot(nrm(sub(k, h)), nrm(sub(f, k))))))), 'foot y z', round(f[1]), round(f[2])))
    print(i, out)
print('cycle', round(T_c, 2), 'step', round(E), 'hips', round(hip_z))
for b in ('thigh_l','calf_l','foot_l'): print(b, 'idle', [round(v,1) for v in P(w(b))])

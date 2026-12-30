"""The black-hoodie kid's animations for the ending: hold, walk, run (on the spot), sit; balloon in his left hand. Rerunnable."""
import unreal, math
X = unreal.AnimPoseExtensions; WS = unreal.AnimPoseSpaces.WORLD; LS = unreal.AnimPoseSpaces.LOCAL
SRC = '/Game/Cartoonyoungboy/Demo/Animations/AS_MM_'; OUT = '/Game/TimeGame/Characters/Kid'; EAL = unreal.EditorAssetLibrary; O = unreal.AnimPoseEvaluationOptions()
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
    elbow = add(shoulder, add(mul(u, x), mul(pl, h))); wrist = add(shoulder, mul(u, D))
    q1, r1 = aim(clav_rot, 'upperarm_' + s, 'lowerarm_' + s, sub(elbow, shoulder)); q2, r2 = aim(r1, 'lowerarm_' + s, 'hand_' + s, sub(wrist, elbow))
    return {'upperarm_' + s: q1, 'lowerarm_' + s: q2, 'hand_' + s: T(l('hand_' + s))}
sh = P(w('upperarm_l')); left = arm('l', sh, T(w('clavicle_l')), (25, 30, 133), (.5, -.3, -1))
for f in ('index', 'middle', 'ring', 'pinky'):
    for i, deg in ((1, 40), (2, 55), (3, 40)):
        b = '%s_0%d_l' % (f, i); h = -math.radians(deg) / 2; left[b] = qm(T(l(b)), (0, 0, math.sin(h), math.cos(h)))
def make(src, name, rots, pos=None, flatten=False):
    p = OUT + '/' + name
    if EAL.does_asset_exist(p): EAL.delete_asset(p)
    a = EAL.duplicate_asset(SRC + src, p); n = unreal.AnimationLibrary.get_num_frames(a); c = a.controller; L = a.get_play_length(); N = n + 1
    sp = unreal.load_asset(SRC + src); have = [str(x) for x in unreal.AnimationLibrary.get_animation_track_names(a)]
    keys = {}
    for b, q in rots.items(): t = l(b); keys[b] = ([t.translation] * N, [unreal.Quat(*q)] * N)
    if pos: keys['pelvis'] = ([V(*pos)] * N, [l('pelvis').rotation] * N)
    if flatten:
        ps = [X.get_anim_pose_at_frame(sp, i, O) for i in range(N)]; rt = T(X.get_bone_pose(ps[0], 'root', WS)); ys = [X.get_bone_pose(q, 'pelvis', WS).translation.y for q in ps]; step = (ys[-1] - ys[0]) / (N - 1)
        t = []
        for i, q in enumerate(ps):
            k = X.get_bone_pose(q, 'pelvis', LS).translation; o = qr(qi(rt), (0, -step * i - ys[0] + 0, 0)); t.append(V(k.x + o[0], k.y + o[1], k.z + o[2]))
        keys['pelvis'] = (t, [X.get_bone_pose(q, 'pelvis', LS).rotation for q in ps])
    c.open_bracket('kid')
    for b, (t, q) in keys.items():
        if b not in have: c.add_bone_curve(b)
        c.set_bone_track_keys(b, t, q, [V(1, 1, 1)] * N)
    c.close_bracket(); a.set_editor_property('enable_root_motion', False); EAL.save_loaded_asset(a)
    for tm in (0, L / 2, L - .01):
        q = X.get_anim_pose_at_time(a, tm, O); print(name, round(tm, 2), {b: [round(v) for v in P(X.get_bone_pose(q, b, WS))] for b in ('pelvis', 'head', 'lowerarm_l', 'hand_l', 'hand_r', 'calf_l', 'foot_l', 'calf_r', 'foot_r')})
    return a
make('Idle', 'AS_Kid_Hold', left); make('Walk_InPlace', 'AS_Kid_Walk', left); make('Run_Fwd', 'AS_Kid_Run', left)
# sitting: hips lower and further back on the bench, thighs forward, shins hanging, right hand on his knee
D = (0, -24, -42); hipL = l('pelvis').translation; rr = T(w('root')); o = qr(qi(rr), D); pelvis = (hipL.x + o[0], hipL.y + o[1], hipL.z + o[2])
sit = dict(left); pr = T(w('pelvis'))
for s, sx in (('l', 1), ('r', -1)):
    q1, r1 = aim(pr, 'thigh_' + s, 'calf_' + s, (.10 * sx, 1, -.06)); q2, r2 = aim(r1, 'calf_' + s, 'foot_' + s, (0, .12, -1))
    sit['thigh_' + s] = q1; sit['calf_' + s] = q2; sit['foot_' + s] = qm(qi(r2), T(w('foot_' + s)))
kn = add(P(w('thigh_r')), D); sit.update(arm('r', add(P(w('upperarm_r')), D), T(w('clavicle_r')), add(kn, (-3, 24, 11)), (-1, -.5, -.3)))
make('Idle', 'AS_Kid_Sit', sit, pos=pelvis)

"""Hands placed by IK on top of the polished clips: the phone really held at the ear, and different idles for the street people.
Run after improve_anims.py (it rewrites the phone clips). Rerunnable. Prints the grip numbers used in TSStoryCharacter.h."""
import unreal, math
X = unreal.AnimPoseExtensions; WS = unreal.AnimPoseSpaces.WORLD; LS = unreal.AnimPoseSpaces.LOCAL; EAL = unreal.EditorAssetLibrary
DIR = '/Game/TimeGame/Characters/Mixamo/Anims/'
O = unreal.AnimPoseEvaluationOptions(); O.set_editor_property('optional_skeletal_mesh', unreal.load_asset('/Game/TimeGame/Characters/Mixamo/Father/Father'))
def qm(a, b): return (a[3]*b[0]+a[0]*b[3]+a[1]*b[2]-a[2]*b[1], a[3]*b[1]-a[0]*b[2]+a[1]*b[3]+a[2]*b[0], a[3]*b[2]+a[0]*b[1]-a[1]*b[0]+a[2]*b[3], a[3]*b[3]-a[0]*b[0]-a[1]*b[1]-a[2]*b[2])
qi = lambda q: (-q[0], -q[1], -q[2], q[3])
qr = lambda q, v: qm(qm(q, (v[0], v[1], v[2], 0)), qi(q))[:3]
Q = lambda t: (t.rotation.x, t.rotation.y, t.rotation.z, t.rotation.w); P = lambda t: t.translation.to_tuple()
add = lambda *v: tuple(sum(c) for c in zip(*v)); sub = lambda a, b: tuple(x - y for x, y in zip(a, b)); mul = lambda a, s: tuple(x * s for x in a)
dot = lambda a, b: sum(x * y for x, y in zip(a, b)); ln = lambda a: math.sqrt(dot(a, a)); nrm = lambda a: mul(a, 1 / ln(a))
cross = lambda a, b: (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def norm4(q): n = math.sqrt(sum(x * x for x in q)); return tuple(x / n for x in q)
def fromto(a, b): a, b = nrm(a), nrm(b); return norm4((*cross(a, b), 1 + dot(a, b)))
def about(ax, deg): h = math.radians(deg) / 2; return (*mul(nrm(ax), math.sin(h)), math.cos(h))
def slerp(a, b, t):
    d = dot(a, b)
    if d < 0: b = mul(b, -1); d = -d
    if d > .9995: return norm4(tuple(x + (y - x) * t for x, y in zip(a, b)))
    w = math.acos(d); return tuple((math.sin((1 - t) * w) * x + math.sin(t * w) * y) / math.sin(w) for x, y in zip(a, b))
def basis(f0, n0, t0, f, n, t):
    """rotation taking one set of axes to another"""
    r1 = fromto(f0, f); n1 = qr(r1, n0); ang = math.degrees(math.atan2(dot(cross(n1, n), f), dot(n1, n))); return qm(about(f, ang), r1)
def quat_of(x, y, z):
    m = [[x[i], y[i], z[i]] for i in range(3)]; t = m[0][0] + m[1][1] + m[2][2]
    if t > 0: s = math.sqrt(t + 1) * 2; return ((m[2][1]-m[1][2])/s, (m[0][2]-m[2][0])/s, (m[1][0]-m[0][1])/s, s/4)
    i = max(range(3), key=lambda k: m[k][k]); j, k = (i + 1) % 3, (i + 2) % 3; s = math.sqrt(1 + m[i][i] - m[j][j] - m[k][k]) * 2
    q = [0] * 4; q[i] = s/4; q[j] = (m[j][i]+m[i][j])/s; q[k] = (m[k][i]+m[i][k])/s; q[3] = (m[k][j]-m[j][k])/s; return tuple(q)
q0 = X.get_anim_pose_at_frame(unreal.load_asset(DIR + 'AS_Idle'), 0, O)
R = lambda b: X.get_ref_bone_pose(q0, b, WS)
FING = ('Index', 'Middle', 'Ring', 'Pinky')
SGN = {'Right': -1, 'Left': 1}
# how the phone lies in the right hand: palm to phone 2.6 cm, its long side a little off the fingers
C20, S20 = math.cos(math.radians(20)), math.sin(math.radians(20)); ALONG, GAP = 9.5, 2.3
_h = R('RightHand'); _c = add(P(_h), (-ALONG, 0, 0), (0, 0, -GAP)); _long = (-C20, S20, 0); _n = (0, 0, -1); _w = cross(_long, _n)
grip = unreal.Transform(rotation=unreal.Quat(*qm(qi(Q(_h)), quat_of(_w, _long, _n))).rotator())
print('GRIP loc', [round(v, 2) for v in qr(qi(Q(_h)), sub(_c, P(_h)))], 'rot', grip.rotation.rotator())

def arm(pose, side, wrist, F, N, pole, curl=(8, 14, 10), thumb=(18, 10, 8)):
    """local rotations for one arm: wrist in place, fingers along F, palm facing N"""
    s = SGN[side]; F = nrm(F); N = nrm(sub(N, mul(F, dot(N, F))))
    f0, n0 = (s, 0, 0), (0, 0, -1); M = basis(f0, n0, None, F, N, None)
    names = [side + b for b in ('Shoulder', 'Arm', 'ForeArm', 'Hand')]
    w = {b: X.get_bone_pose(pose, b, WS) for b in names}
    sh, a, b = P(w[names[1]]), ln(P(X.get_bone_pose(pose, names[2], LS))), ln(P(X.get_bone_pose(pose, names[3], LS)))
    d = sub(wrist, sh); D = min(max(ln(d), abs(a - b) + 1), a + b - .4); u = nrm(d); pl = nrm(sub(pole, mul(u, dot(pole, u))))
    x = (a*a - b*b + D*D) / (2*D); el = add(sh, mul(u, x), mul(pl, math.sqrt(max(a*a - x*x, 0)))); wr = add(sh, mul(u, D))
    rU, rF, rH = Q(R(names[1])), Q(R(names[2])), Q(R(names[3]))
    dU, dF = sub(P(R(names[2])), P(R(names[1]))), sub(P(R(names[3])), P(R(names[2])))
    # keep the shoulder's own twist from the clip, and share the wrist's twist along the forearm
    nowdir = sub(P(w[names[2]]), sh); wU = qm(fromto(nowdir, sub(el, sh)), Q(w[names[1]]))
    fd = sub(wr, el); along_hand = qm(fromto(qr(M, dF), fd), qm(M, rF))
    T_u = qm(wU, qi(rU)); along_arm = qm(fromto(qr(T_u, dF), fd), qm(T_u, rF))
    wF = slerp(along_arm, along_hand, .6); wH = qm(M, rH)
    out = {names[1]: qm(qi(Q(w[names[0]])), wU), names[2]: qm(qi(wU), wF), names[3]: qm(qi(wF), wH)}
    ax = cross(F, N)
    for f in FING:
        par, acc = wH, 0
        for k in (1, 2, 3):
            bn = '%sHand%s%d' % (side, f, k); acc += curl[k - 1]; r = qm(about(ax, acc), qm(M, Q(R(bn)))); out[bn] = qm(qi(par), r); par = r
    par, acc = wH, 0
    for k in (1, 2, 3):
        bn = '%sHandThumb%d' % (side, k); acc += thumb[k - 1]; r = qm(about(ax, acc), qm(M, Q(R(bn)))); out[bn] = qm(qi(par), r); par = r
    return out
def hold(center, U, N):
    """wrist and finger direction that put the gripped phone at center, top towards U, screen facing N"""
    U = nrm(U); N = nrm(sub(N, mul(U, dot(N, U)))); B = mul(cross(U, N), -1)
    F = sub(mul(U, C20), mul(B, S20)); return sub(sub(center, mul(F, ALONG)), mul(N, GAP)), F, N

def write(src, dst, fn):
    a0 = unreal.load_asset(DIR + src); N = unreal.AnimationLibrary.get_num_frames(a0) + 1
    poses = [X.get_anim_pose_at_frame(a0, i, O) for i in range(N)]
    if dst != src:
        # never delete it: the people in the level point at it. A first copy takes every bone; later runs only rewrite the hands and head
        a = unreal.load_asset(DIR + dst) if EAL.does_asset_exist(DIR + dst) else EAL.duplicate_asset(DIR + src, DIR + dst)
    else: a = a0
    keys = {}
    for i, p in enumerate(poses):
        for b, (r, w) in fn(p, i / (N - 1)).items():
            l = X.get_bone_pose(p, b, LS); k = keys.setdefault(b, ([], [])); k[0].append(l.translation); k[1].append(unreal.Quat(*(slerp(Q(l), r, w) if w < 1 else r)))
    c = a.controller; have = [str(x).lower() for x in unreal.AnimationLibrary.get_animation_track_names(a)]; c.open_bracket('hands')
    for b, (t, r) in keys.items():
        if b.lower() not in have: c.add_bone_curve(b)
        c.set_bone_track_keys(b, t, r, [unreal.Vector(1, 1, 1)] * N)
    c.close_bracket(); EAL.save_loaded_asset(a); print('wrote', dst, N)
full = lambda d, w=1.0: {b: (r, w) for b, r in d.items()}
def nod(p, neck, head, yaw=0.0):
    """tip the head forward (degrees), local rotations"""
    out = {}; acc = (0, 0, 0, 1)
    for b, par, deg in (('Neck', 'Spine2', neck), ('Head', 'Neck', head)):
        parw = qm(acc, Q(X.get_bone_pose(p, par, WS))); acc = qm(qm(about((0, 0, 1), yaw / 2), about((1, 0, 0), -deg)), acc)
        out[b] = qm(qi(parw), qm(acc, Q(X.get_bone_pose(p, b, WS))))
    return out

def call(p, t):
    h = X.get_bone_pose(p, 'Head', WS); H = qm(Q(h), qi(Q(R('Head'))))
    wr, F, N = hold(add(P(h), qr(H, (-10.5, 2.2, 3.6))), qr(H, (.10, -.42, .9)), qr(H, (.97, -.16, -.18)))
    return full(arm(p, 'Right', wr, F, N, (-.55, .5, -1)))
for n in ('AS_PhoneStandTalk', 'AS_PhoneWalkTalk'): write(n, n, call)
def text(p, t):
    s = P(X.get_bone_pose(p, 'Spine2', WS))
    wr, F, N = hold(add(s, (-7, 31, -7)), (.12, .55, .83), (.1, -.8, .55))
    d = full(arm(p, 'Right', wr, F, N, (-.55, -.25, -1))); d.update(full(nod(p, 11, 13))); return d
write('AS_Idle', 'AS_Crowd_Text', text)
def back(p, t):
    h = P(X.get_bone_pose(p, 'Hips', WS)); d = full(arm(p, 'Left', add(h, (5, -19, 0)), (-.8, -.1, -.55), (0, -1, 0), (.7, -1, 0), (26, 38, 28)))
    d.update(full(arm(p, 'Right', add(h, (-6, -22, 1)), (.85, -.1, -.45), (0, -1, 0), (-.7, -1, 0), (26, 38, 28)))); return d
write('AS_Idle2', 'AS_Crowd_Back', back)
ss = lambda a, b, v: (lambda x: x * x * (3 - 2 * x))(max(0.0, min(1.0, (v - a) / (b - a))))
def watch(p, t):
    w = ss(.34, .42, t) * (1 - ss(.62, .72, t)); wh = ss(.32, .42, t) * (1 - ss(.60, .68, t))
    s = P(X.get_bone_pose(p, 'Spine2', WS)); d = full(arm(p, 'Left', add(s, (7, 27, -9)), (-.92, .3, .12), (0, -.25, -1), (.8, .1, -1), (18, 25, 18)), w)
    d.update(full(nod(p, 9, 14, 8), wh)); return d
write('AS_Idle', 'AS_Crowd_Watch', watch)

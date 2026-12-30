import unreal, math
EAL = unreal.EditorAssetLibrary
X = unreal.AnimPoseExtensions
W = unreal.AnimPoseSpaces.WORLD
L = unreal.AnimPoseSpaces.LOCAL
MESH = '/Game/Fab/Cartoon_Asian_Boy/Asian_Boy/SkeletalMeshes/Asian_Boy'
OUT = '/Game/TimeGame/Characters/Boy'
NAME = 'AS_Boy_HoldBalloon'

# ---------- tiny quaternion toolkit (x, y, z, w)
def qmul(a, b):
    ax, ay, az, aw = a; bx, by, bz, bw = b
    return (aw*bx + ax*bw + ay*bz - az*by, aw*by - ax*bz + ay*bw + az*bx,
            aw*bz + ax*by - ay*bx + az*bw, aw*bw - ax*bx - ay*by - az*bz)
def qconj(a): return (-a[0], -a[1], -a[2], a[3])
def qnorm(a):
    n = math.sqrt(sum(v*v for v in a)); return tuple(v/n for v in a)
def axis_angle(axis, deg):
    n = math.sqrt(sum(v*v for v in axis)); h = math.radians(deg)/2
    s = math.sin(h)/n
    return (axis[0]*s, axis[1]*s, axis[2]*s, math.cos(h))
def rot(q, v):
    p = qmul(qmul(q, (v[0], v[1], v[2], 0.0)), qconj(q)); return (p[0], p[1], p[2])
def norm(v):
    n = math.sqrt(sum(c*c for c in v)); return tuple(c/n for c in v)
def cross(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def dot(a, b): return sum(x*y for x, y in zip(a, b))
def from_to(a, b):
    a, b = norm(a), norm(b); d = dot(a, b)
    if d > 0.99999: return (0, 0, 0, 1)
    if d < -0.99999:
        ax = cross(a, (0, 0, 1)); ax = ax if sum(c*c for c in ax) > 1e-6 else cross(a, (0, 1, 0))
        return axis_angle(ax, 180)
    c = cross(a, b); return qnorm((c[0], c[1], c[2], 1 + d))
def tq(q): return (q.x, q.y, q.z, q.w)
def uq(t): return unreal.Quat(t[0], t[1], t[2], t[3])

sk = unreal.load_asset(MESH).get_editor_property('skeleton')
pose = sk.get_reference_pose()
names = [str(n) for n in X.get_bone_names(pose)]
def wpos(n):
    t = X.get_bone_pose(pose, n, W).translation; return (t.x, t.y, t.z)
def wrot(n): return tq(X.get_bone_pose(pose, n, W).rotation)
def lxf(n): return X.get_bone_pose(pose, n, L)
def lrot(n): return tq(lxf(n).rotation)

# parents of the bones we move (rigify-style rig: shoulder -> arm -> forearm -> hand -> finger 1 -> 2 -> 3)
tracks = {}      # bone -> new local quat
def do_chain(side, d_arm, d_fore, curl_deg, fingers=True):
    s = side
    arm, fore, hand, shoulder = 'arm_stretch_' + s, 'forearm_stretch_' + s, 'hand_' + s, 'shoulder_' + s
    dir_arm0 = norm(tuple(b - a for a, b in zip(wpos(arm), wpos(fore))))
    dir_fore0 = norm(tuple(b - a for a, b in zip(wpos(fore), wpos(hand))))
    D1 = from_to(dir_arm0, d_arm)
    P = wrot(shoulder)
    tracks[arm] = qmul(qmul(qconj(P), qmul(D1, P)), lrot(arm))
    armNew = qmul(D1, wrot(arm))
    D2 = from_to(rot(D1, dir_fore0), d_fore)
    tracks[fore] = qmul(qmul(qconj(armNew), qmul(D2, armNew)), lrot(fore))
    foreNew = qmul(D2, qmul(D1, wrot(fore)))
    handNew = qmul(D2, qmul(D1, wrot(hand)))
    # palm normal starts pointing down; after the arm moves it follows
    if fingers and curl_deg:
        palm_axis = rot(qmul(D2, D1), (0, 1, 0)) if s == 'l' else rot(qmul(D2, D1), (0, -1, 0))
        Rc = axis_angle(palm_axis, curl_deg)
        for f in ('index', 'middle', 'ring', 'pinky'):
            parentNew = handNew
            for k in (1, 2, 3):
                b = 'c_%s%d_%s' % (f, k, s)
                if b not in names: continue
                tracks[b] = qmul(qmul(qconj(parentNew), qmul(Rc, parentNew)), lrot(b))
                parentNew = qmul(parentNew, tracks[b])
    return D1, D2

# facing +Y, up +Z. "_l" bones sit on the +X side. The boy holds the balloon with that hand, string coming out of the fist.
do_chain('l', d_arm=(0.28, 0.20, -0.94), d_fore=(0.05, 0.78, 0.62), curl_deg=75)
# other arm hangs relaxed with a slight bend
do_chain('r', d_arm=(-0.22, 0.05, -0.97), d_fore=(-0.10, 0.35, -0.93), curl_deg=25)

# ---------- build the sequence
if EAL.does_asset_exist(OUT + '/' + NAME):
    anim = unreal.load_asset(OUT + '/' + NAME)
else:
    f = unreal.AnimSequenceFactory(); f.set_editor_property('target_skeleton', sk)
    anim = unreal.AssetToolsHelpers.get_asset_tools().create_asset(NAME, OUT, unreal.AnimSequence, f)
motion = {  # bone: [(local axis, degrees, cycles per loop, phase)] - breathing, a gentle sway and looking around
    'spine_02_x': [((1, 0, 0), 1.3, 2, 0.0)],
    'spine_03_x': [((1, 0, 0), 1.0, 2, 0.6), ((0, 1, 0), 1.5, 1, 0.0)],
    'neck_x': [((0, 1, 0), 3.0, 1, 0.4)],
    'head_x': [((0, 1, 0), 9.0, 1, 0.9), ((1, 0, 0), 2.5, 2, 0.2)],
    'arm_stretch_r': [((1, 0, 0), 2.0, 2, 0.3), ((0, 0, 1), 1.5, 1, 0.0)],
    'forearm_stretch_l': [((1, 0, 0), 2.0, 2, 1.0)],
}
FRAMES = 120
def key_rot(b, f):
    base = tracks.get(b) or lrot(b)
    for ax, deg, cyc, ph in motion.get(b, []):
        base = qmul(base, axis_angle(ax, deg * math.sin(2 * math.pi * cyc * f / FRAMES + ph)))
    return base
for b in motion:
    tracks.setdefault(b, lrot(b))
ctrl = anim.controller
ctrl.open_bracket('Boy hold balloon pose')
ctrl.remove_all_bone_tracks()
ctrl.set_frame_rate(unreal.FrameRate(30, 1))
ctrl.set_number_of_frames(unreal.FrameNumber(FRAMES))
nkeys = FRAMES + 1
for b, q in tracks.items():
    t = lxf(b)
    ctrl.add_bone_curve(b)
    rots = [uq(key_rot(b, f)) for f in range(nkeys)] if b in motion else [uq(q)] * nkeys
    ctrl.set_bone_track_keys(b, [t.translation] * nkeys, rots, [t.scale3d] * nkeys)
ctrl.close_bracket()
EAL.save_loaded_asset(anim)
print('built', NAME, 'tracks', len(tracks), 'frames', anim.get_editor_property('number_of_sampled_frames') if hasattr(anim, 'number_of_sampled_frames') else '?', 'length', anim.get_editor_property('sequence_length'))

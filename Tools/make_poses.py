"""Builds AS_Reach (stretching up for the balloon) and AS_Sit from the idle pose, and gives them to the father and the boy."""
import unreal, math
D = '/Game/TimeGame/Characters/Mixamo/'
X = unreal.AnimPoseExtensions
LOCAL = unreal.AnimPoseSpaces.LOCAL; COMP = unreal.AnimPoseSpaces.WORLD
FRAMES = 60; NK = FRAMES + 1

def qmul(a, b):
    ax, ay, az, aw = a; bx, by, bz, bw = b
    return (aw*bx + ax*bw + ay*bz - az*by, aw*by - ax*bz + ay*bw + az*bx, aw*bz + ax*by - ay*bx + az*bw, aw*bw - ax*bx - ay*by - az*bz)
def qinv(q): return (-q[0], -q[1], -q[2], q[3])
def norm(v):
    l = math.sqrt(sum(c*c for c in v)) or 1.0
    return tuple(c/l for c in v)
def between(a, b):
    a, b = norm(a), norm(b)
    d = sum(i*j for i, j in zip(a, b))
    c = (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
    q = (c[0], c[1], c[2], 1.0 + d)
    l = math.sqrt(sum(i*i for i in q)) or 1.0
    return tuple(i/l for i in q)
def axis_angle(axis, deg):
    a = norm(axis); h = math.radians(deg) / 2; s = math.sin(h)
    return (a[0]*s, a[1]*s, a[2]*s, math.cos(h))
def quat(t): return (t.rotation.x, t.rotation.y, t.rotation.z, t.rotation.w)
def vec(t): return (t.translation.x, t.translation.y, t.translation.z)

idle = unreal.load_asset(D + 'Anims/AS_Idle')
skeleton = unreal.load_asset(D + 'Father/Father_Skeleton')
pose = X.get_anim_pose_at_time(idle, 0.0, unreal.AnimPoseEvaluationOptions())
names = [str(n) for n in X.get_bone_names(pose)]
base = {b: X.get_bone_pose(pose, b, LOCAL) for b in names}
world = {b: X.get_bone_pose(pose, b, COMP) for b in names}
print('hips', vec(world['Hips']), 'lefthand', vec(world['LeftHand']), 'lefttoe', vec(world['LeftToeBase']))

def build(name, aims, hips_z=None, motion={}):
    """aims: (bone, child, direction in component space), parents before children."""
    local = {b: quat(base[b]) for b in names}
    done = {}   # bone -> component-space rotation after its change
    parent_delta = {}
    parents = {'Spine': 'Hips', 'Spine1': 'Spine', 'Spine2': 'Spine1', 'Neck': 'Spine2', 'Head': 'Neck'}
    for s in ('Left', 'Right'):
        parents.update({s+'Shoulder': 'Spine2', s+'Arm': s+'Shoulder', s+'ForeArm': s+'Arm', s+'Hand': s+'ForeArm',
                        s+'UpLeg': 'Hips', s+'Leg': s+'UpLeg', s+'Foot': s+'Leg'})
    def delta_of(b):      # rotation added in component space by changed ancestors
        while b in parents:
            b = parents[b]
            if b in parent_delta: return parent_delta[b]
        return (0.0, 0.0, 0.0, 1.0)
    for bone, child, direction in aims:
        pd = delta_of(bone)
        cur = qmul(pd, quat(world[bone]))
        v = tuple(c - p for c, p in zip(vec(world[child]), vec(world[bone])))
        q = pd
        r = qmul(qmul(q, (v[0], v[1], v[2], 0.0)), qinv(q))[:3]
        turn = between(r, direction)
        new = qmul(turn, cur)
        par = parents[bone]
        par_rot = qmul(delta_of(bone), quat(world[par]))
        local[bone] = qmul(qinv(par_rot), new)
        parent_delta[bone] = qmul(turn, pd)
    def rot(b, f):
        q = local[b]
        for ax, deg in motion.get(b, []):
            q = qmul(q, axis_angle(ax, deg * math.sin(2 * math.pi * f / FRAMES)))
        return unreal.Quat(*q)
    def pos(b, f):
        t = base[b].translation
        if b == 'Hips' and hips_z is not None:
            return unreal.Vector(t.x, t.y, t.z * hips_z)
        return t
    path = D + 'Anims/' + name
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        anim = unreal.load_asset(path)
    else:
        factory = unreal.AnimSequenceFactory()
        factory.set_editor_property('target_skeleton', skeleton)
        anim = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, D + 'Anims', unreal.AnimSequence, factory)
    ctrl = anim.controller
    ctrl.open_bracket(name)
    ctrl.remove_all_bone_tracks()
    ctrl.set_frame_rate(unreal.FrameRate(30, 1))
    ctrl.set_number_of_frames(unreal.FrameNumber(FRAMES))
    for b in names:
        ctrl.add_bone_curve(b)
        ctrl.set_bone_track_keys(b, [pos(b, f) for f in range(NK)], [rot(b, f) for f in range(NK)], [base[b].scale3d] * NK)
    ctrl.close_bracket()
    unreal.EditorAssetLibrary.save_loaded_asset(anim)
    p = X.get_anim_pose_at_time(anim, 0.0, unreal.AnimPoseEvaluationOptions())
    for b in ('Hips', 'Head', 'RightHand', 'LeftHand', 'LeftLeg', 'LeftFoot'):
        print(' ', name, b, tuple(round(c) for c in vec(X.get_bone_pose(p, b, COMP))))
    return anim

# the mesh faces +Y, up is +Z, the character's left is +X
reach = build('AS_Reach', [
    ('Spine', 'Spine1', (0, 0.18, 1)),
    ('Neck', 'Head', (0, -0.1, 1)),
    ('RightArm', 'RightForeArm', (-0.2, 0.55, 0.8)), ('RightForeArm', 'RightHand', (-0.05, 0.5, 0.85)),
    ('LeftArm', 'LeftForeArm', (0.45, 0.45, 0.1)), ('LeftForeArm', 'LeftHand', (0.2, 0.9, 0.3)),
], motion={'RightArm': [((1, 0, 0), 5.0)], 'Spine1': [((1, 0, 0), 3.0)]})

sit_aims = []
for s, x in (('Left', 0.1), ('Right', -0.1)):
    sit_aims += [(s+'UpLeg', s+'Leg', (x, 1, 0.02)), (s+'Leg', s+'Foot', (0, 0.12, -1)), (s+'Foot', s+'ToeBase', (0, 1, -0.4)),
                 (s+'Arm', s+'ForeArm', (x * 1.5, 0.15, -1)), (s+'ForeArm', s+'Hand', (-x, 1, -0.35))]
sit = build('AS_Sit', sit_aims, hips_z=0.56, motion={'Spine1': [((1, 0, 0), 1.5)], 'Head': [((1, 0, 0), 6.0), ((0, 1, 0), 4.0)],
    'RightArm': [((1, 0, 0), 10.0)], 'RightForeArm': [((0, 0, 1), 18.0)], 'RightHand': [((1, 0, 0), 15.0)]})   # nods and talks with one hand

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
sd = [a for a in EAS.get_all_level_actors() if isinstance(a, unreal.TSScenarioDirector)]
if sd and hasattr(unreal.TSStoryCharacter, 'reach_anim') or sd:
    for who in ('father',):   # the boy has his own skeleton: make_boy_poses.py
        c = sd[0].get_editor_property(who)
        try:
            c.set_editor_property('reach_anim', reach); c.set_editor_property('sit_anim', sit)
            print('assigned', who)
        except Exception as e:
            print('not assigned yet (compile first)', e)

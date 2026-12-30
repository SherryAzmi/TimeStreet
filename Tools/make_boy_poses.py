"""The boy has his own skeleton: builds his walk, run and sit from the balloon-holding pose."""
import unreal, math
X = unreal.AnimPoseExtensions
W = unreal.AnimPoseSpaces.WORLD; L = unreal.AnimPoseSpaces.LOCAL
OUT = '/Game/TimeGame/Characters/Boy'

def qmul(a, b):
    ax, ay, az, aw = a; bx, by, bz, bw = b
    return (aw*bx + ax*bw + ay*bz - az*by, aw*by - ax*bz + ay*bw + az*bx, aw*bz + ax*by - ay*bx + az*bw, aw*bw - ax*bx - ay*by - az*bz)
def qinv(q): return (-q[0], -q[1], -q[2], q[3])
def rx(deg):
    h = math.radians(deg) / 2; return (math.sin(h), 0.0, 0.0, math.cos(h))
def q(t): return (t.rotation.x, t.rotation.y, t.rotation.z, t.rotation.w)
def rot(a, v): return qmul(qmul(a, (v[0], v[1], v[2], 0.0)), qinv(a))[:3]

base_anim = unreal.load_asset(OUT + '/AS_Boy_HoldBalloon')
skeleton = unreal.load_asset('/Game/Fab/Cartoon_Asian_Boy/Asian_Boy/SkeletalMeshes/Asian_Boy_Skeleton')
pose = X.get_anim_pose_at_time(base_anim, 0.0, unreal.AnimPoseEvaluationOptions())
names = [str(n) for n in X.get_bone_names(pose)]
local = {b: X.get_bone_pose(pose, b, L) for b in names}
world = {b: X.get_bone_pose(pose, b, W) for b in names}

def build(name, frames, legs, drop=0.0):
    """legs(side, phase) -> (thigh forward angle, shin forward angle) in degrees."""
    keys = {}
    for s, off in (('l', 0.0), ('r', math.pi)):
        for bone, parent, which in (('thigh_stretch_' + s, 'root_x', 0), ('leg_stretch_' + s, 'thigh_stretch_' + s, 1), ('foot_' + s, 'leg_stretch_' + s, 2)):
            out = []
            for f in range(frames + 1):
                a = legs(2 * math.pi * f / frames + off)
                angle = (a[0], a[1], 0.0)[which]
                above = (0.0, a[0], a[1])[which]
                par = qmul(rx(above), q(world[parent]))
                out.append(unreal.Quat(*qmul(qinv(par), qmul(rx(angle), q(world[bone])))))
            keys[bone] = out
    hips = local['root_x'].translation
    down = rot(qinv(q(world['root_ProxyTrueRootJoint'])), (0.0, 0.0, -drop))
    path = OUT + '/' + name
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        anim = unreal.load_asset(path)
    else:
        factory = unreal.AnimSequenceFactory(); factory.set_editor_property('target_skeleton', skeleton)
        anim = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, OUT, unreal.AnimSequence, factory)
    c = anim.controller
    c.open_bracket(name)
    c.remove_all_bone_tracks()
    c.set_frame_rate(unreal.FrameRate(30, 1))
    c.set_number_of_frames(unreal.FrameNumber(frames))
    for b in names:
        p = local[b].translation
        if b == 'root_x': p = unreal.Vector(hips.x + down[0], hips.y + down[1], hips.z + down[2])
        r = keys.get(b) or [local[b].rotation] * (frames + 1)
        c.add_bone_curve(b)
        c.set_bone_track_keys(b, [p] * (frames + 1), r, [local[b].scale3d] * (frames + 1))
    c.close_bracket()
    unreal.EditorAssetLibrary.save_loaded_asset(anim)
    check = X.get_anim_pose_at_time(anim, 0.0, unreal.AnimPoseEvaluationOptions())
    for b in ('root_x', 'leg_stretch_l', 'foot_l', 'head_x'):
        t = X.get_bone_pose(check, b, W).translation
        print(' ', name, b, round(t.x), round(t.y), round(t.z))
    return anim

def gait(swing, knee):
    return lambda p: (swing * math.sin(p), swing * math.sin(p) - knee * max(0.0, math.cos(p)) - 4.0)
walk = build('AS_Boy_Walk', 30, gait(28.0, 40.0))
run = build('AS_Boy_Run', 20, gait(45.0, 80.0))
sit = build('AS_Boy_Sit', 30, lambda p: (78.0, 4.0), drop=40.0)

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
sd = [a for a in EAS.get_all_level_actors() if isinstance(a, unreal.TSScenarioDirector)][0]
boy = sd.get_editor_property('boy')
boy.modify()
boy.set_editor_property('walk_anim', walk); boy.set_editor_property('run_anim', run); boy.set_editor_property('sit_anim', sit)
boy.set_editor_property('walk_anim_speed', 140.0); boy.set_editor_property('run_anim_speed', 420.0)
m = boy.get_editor_property('mesh')
print('boy actor z', boy.get_actor_location().z, 'mesh z', m.get_editor_property('relative_location').z, 'scale', m.get_editor_property('relative_scale3d').z)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()

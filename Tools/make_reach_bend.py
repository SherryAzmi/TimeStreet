"""Builds AS_Reach (grabbing up at the balloon, swiping), AS_RunReach (running with the right hand up after it)
and AS_BendPick (bending at the waist to pick the phone up from the road, instead of squatting)."""
import unreal, math
src = open(r'C:\ohq\unreal\Shahrat\Tools\make_poses.py', encoding='utf8').read()
exec(src[:src.index('def build(')])
D = '/Game/TimeGame/Characters/Mixamo/'
PARENTS = {'Spine': 'Hips', 'Spine1': 'Spine', 'Spine2': 'Spine1', 'Neck': 'Spine2', 'Head': 'Neck'}
for s in ('Left', 'Right'):
    PARENTS.update({s+'Shoulder': 'Spine2', s+'Arm': s+'Shoulder', s+'ForeArm': s+'Arm', s+'Hand': s+'ForeArm',
                    s+'UpLeg': 'Hips', s+'Leg': s+'UpLeg', s+'Foot': s+'Leg', s+'ToeBase': s+'Foot'})

def aimed(aims):
    """local rotations after pointing each bone at a direction (component space; the mesh faces +Y, its left is +X)"""
    local = {b: quat(base[b]) for b in names}
    parent_delta = {}
    def delta_of(b):
        while b in PARENTS:
            b = PARENTS[b]
            if b in parent_delta: return parent_delta[b]
        return (0.0, 0.0, 0.0, 1.0)
    for bone, child, direction in aims:
        pd = delta_of(bone)
        cur = qmul(pd, quat(world[bone]))
        v = tuple(c - p for c, p in zip(vec(world[child]), vec(world[bone])))
        r = qmul(qmul(pd, (v[0], v[1], v[2], 0.0)), qinv(pd))[:3]
        turn = between(r, direction)
        par_rot = qmul(delta_of(bone), quat(world[PARENTS[bone]]))
        local[bone] = qmul(qinv(par_rot), qmul(turn, cur))
        parent_delta[bone] = qmul(turn, pd)
    return local

def slerp(a, b, t):
    d = sum(x * y for x, y in zip(a, b))
    if d < 0: b = tuple(-x for x in b); d = -d
    if d > 0.9995: q = tuple(x + (y - x) * t for x, y in zip(a, b))
    else:
        th = math.acos(d); s = math.sin(th)
        q = tuple((math.sin((1 - t) * th) * x + math.sin(t * th) * y) / s for x, y in zip(a, b))
    l = math.sqrt(sum(x * x for x in q)); return tuple(x / l for x in q)

def write(name, frames, rot, pos):
    path = D + 'Anims/' + name
    if unreal.EditorAssetLibrary.does_asset_exist(path): anim = unreal.load_asset(path)
    else:
        f = unreal.AnimSequenceFactory(); f.set_editor_property('target_skeleton', skeleton)
        anim = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, D + 'Anims', unreal.AnimSequence, f)
    c = anim.controller
    c.open_bracket(name); c.remove_all_bone_tracks()
    c.set_frame_rate(unreal.FrameRate(30, 1)); c.set_number_of_frames(unreal.FrameNumber(frames))
    for b in names:
        c.add_bone_curve(b)
        c.set_bone_track_keys(b, [pos(b, f) for f in range(frames + 1)], [unreal.Quat(*rot(b, f)) for f in range(frames + 1)], [base[b].scale3d] * (frames + 1))
    c.close_bracket()
    print(name, unreal.EditorAssetLibrary.save_loaded_asset(anim, False))
    return anim
keep = lambda b, f: base[b].translation

# 1) reaching up: the right hand grabs at the balloon in quick swipes, up on the toes, the left arm for balance
reach = aimed([('Spine', 'Spine1', (0, 0.22, 1)), ('Neck', 'Head', (0, -0.15, 1)),
               ('RightArm', 'RightForeArm', (-0.15, 0.6, 0.78)), ('RightForeArm', 'RightHand', (-0.05, 0.55, 0.83)),
               ('LeftArm', 'LeftForeArm', (0.55, 0.35, 0.05)), ('LeftForeArm', 'LeftHand', (0.25, 0.85, 0.25))])
SW = {'RightArm': ((1, 0, 0), 16.0, 0.0), 'RightForeArm': ((1, 0, 0), 14.0, 0.6), 'RightHand': ((1, 0, 0), 25.0, 1.1),
      'Spine1': ((1, 0, 0), 3.0, 0.3), 'Head': ((0, 0, 1), 6.0, 0.2)}
def reach_rot(b, f):
    q = reach[b]
    if b in SW:
        ax, deg, ph = SW[b]; q = qmul(q, axis_angle(ax, deg * math.sin(2 * math.pi * 2 * f / 60 + ph)))
    return q
def reach_pos(b, f):
    t = base[b].translation
    return unreal.Vector(t.x, t.y, t.z + 3.0 + 2.0 * math.sin(2 * math.pi * 2 * f / 60)) if b == 'Hips' else t
write('AS_Reach', 60, reach_rot, reach_pos)

# 2) running with the right arm stretched up after the balloon (the run's legs, the reach's arm and head)
run = unreal.load_asset(D + 'Anims/AS_Run')
n = unreal.AnimationLibrary.get_num_frames(run); L = run.get_play_length()
ARM = [b for b in names if b.startswith('RightHand') or b in ('RightShoulder', 'RightArm', 'RightForeArm', 'Neck', 'Head')]
runp = [X.get_anim_pose_at_time(run, L * i / n, unreal.AnimPoseEvaluationOptions()) for i in range(n + 1)]
def rr_rot(b, f):
    if b in ARM:
        q = reach[b]
        if b == 'RightArm': q = qmul(q, axis_angle((1, 0, 0), 12.0 * math.sin(2 * math.pi * f / n)))
        return q
    return quat(X.get_bone_pose(runp[f], b, LOCAL))
rr = write('AS_RunReach', n, rr_rot, lambda b, f: X.get_bone_pose(runp[f], b, LOCAL).translation)

# 3) bending down at the waist to pick the phone up (knees a little bent, right hand to the ground), from standing
bend = aimed([('LeftUpLeg', 'LeftLeg', (0.1, 0.32, -1)), ('LeftLeg', 'LeftFoot', (0, -0.22, -1)), ('LeftFoot', 'LeftToeBase', (0, 1, -0.45)),
              ('RightUpLeg', 'RightLeg', (-0.1, 0.42, -1)), ('RightLeg', 'RightFoot', (0, -0.28, -1)), ('RightFoot', 'RightToeBase', (0, 1, -0.45)),
              ('Spine', 'Spine1', (0, 0.75, 0.66)), ('Spine1', 'Spine2', (0, 0.9, 0.42)), ('Spine2', 'Neck', (0, 0.95, 0.3)),
              ('Neck', 'Head', (0, 0.75, -0.2)),
              ('RightArm', 'RightForeArm', (-0.12, 0.45, -1)), ('RightForeArm', 'RightHand', (0, 0.35, -1)),
              ('LeftArm', 'LeftForeArm', (0.25, 0.3, -1)), ('LeftForeArm', 'LeftHand', (0.15, 0.5, -0.8))])
FR = 60
def ease(f): return 0.5 - 0.5 * math.cos(math.pi * min(1.0, f / 21.0))
def bend_rot(b, f):
    q = slerp(quat(base[b]), bend[b], ease(f))
    if b == 'RightHand' and f > 21: q = qmul(q, axis_angle((1, 0, 0), 10.0 * math.sin((f - 21) / 6.0)))
    return q
def bend_pos(b, f):
    t = base[b].translation
    if b == 'Hips': return unreal.Vector(t.x, t.y - 8.0 * ease(f), t.z - 11.0 * ease(f))
    return t
write('AS_BendPick', FR, bend_rot, bend_pos)

# hand / toe heights of the bent pose, to check it reaches the ground and the feet stay down
a = unreal.load_asset(D + 'Anims/AS_BendPick')
p = X.get_anim_pose_at_time(a, a.get_play_length(), unreal.AnimPoseEvaluationOptions())
for b in ('Hips', 'Head', 'RightHand', 'LeftToeBase', 'RightToeBase', 'LeftFoot'):
    print('bend', b, tuple(round(c) for c in vec(X.get_bone_pose(p, b, COMP))))
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for x in EAS.get_all_level_actors():
    if isinstance(x, unreal.TSScenarioDirector):
        f = x.get_editor_property('father')
        f.set_editor_property('reach_anim', unreal.load_asset(D + 'Anims/AS_Reach'))
        f.set_editor_property('run_reach_anim', rr)
        x.set_editor_property('accident_green_at', 59.0)
        print('father anims set, accident at 59')
    elif isinstance(x, unreal.TSStoryCharacter) and x.get_actor_label() != 'Father':
        ia = x.get_editor_property('idle_anim')
        if ia and ia.get_name() == 'AS_Idle':
            x.set_editor_property('b_texting_phone', True); print('texting', x.get_actor_label())
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()

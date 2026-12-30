"""AS_BendPick again, but he never freezes: bent down, the hand keeps stretching for the phone and grabbing."""
import unreal, math
mine = open(r'C:\ohq\unreal\Shahrat\Tools\make_reach_bend.py', encoding='utf8').read()
exec(mine[:mine.index('# 1) reaching up')])
# knees well bent and the back flat, so the hand gets down to the road
bend = aimed([('LeftUpLeg', 'LeftLeg', (0.12, 0.85, -0.55)), ('LeftLeg', 'LeftFoot', (0, -0.62, -0.78)), ('LeftFoot', 'LeftToeBase', (0, 1, -0.45)),
              ('RightUpLeg', 'RightLeg', (-0.12, 0.9, -0.45)), ('RightLeg', 'RightFoot', (0, -0.66, -0.75)), ('RightFoot', 'RightToeBase', (0, 1, -0.45)),
              ('Spine', 'Spine1', (0, 0.9, 0.35)), ('Spine1', 'Spine2', (0, 1, 0.02)), ('Spine2', 'Neck', (0, 0.97, -0.2)),
              ('Neck', 'Head', (0, 0.85, 0.1)),
              ('RightArm', 'RightForeArm', (-0.08, 0.35, -1)), ('RightForeArm', 'RightHand', (0, 0.25, -1)),
              ('LeftArm', 'LeftForeArm', (0.35, 0.5, -0.8)), ('LeftForeArm', 'LeftHand', (0.0, 0.6, -0.5))])
FR = 90
def ease(f): return 0.5 - 0.5 * math.cos(math.pi * min(1.0, f / 14.0))
# one single grab: the arm stretches out to the phone and the hand closes on it, and stays
GRAB = {'RightArm': 8.0, 'RightForeArm': 16.0, 'RightHand': 28.0}
def bend_rot(b, f):
    q = slerp(quat(base[b]), bend[b], ease(f))
    if b in GRAB and f > 12:
        u = min(1.0, (f - 12) / 14.0)
        q = qmul(q, axis_angle((1, 0, 0), GRAB[b] * u * u * (3 - 2 * u)))
    return q
def bend_pos(b, f):
    t = base[b].translation
    if b == 'Hips': return unreal.Vector(t.x, t.y - 14.0 * ease(f), t.z - 36.0 * ease(f))
    return t
write('AS_BendPick', FR, bend_rot, bend_pos)

a = unreal.load_asset(D + 'Anims/AS_BendPick')
for t in (0.5, 0.9):
    p = X.get_anim_pose_at_time(a, t, unreal.AnimPoseEvaluationOptions())
    print(t, {b: [round(c) for c in vec(X.get_bone_pose(p, b, COMP))] for b in ('RightHand', 'Head', 'Hips', 'LeftFoot', 'RightFoot', 'LeftToeBase')})

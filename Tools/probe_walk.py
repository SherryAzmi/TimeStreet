import unreal, math
X = unreal.AnimPoseExtensions; WS = unreal.AnimPoseSpaces.WORLD; O = unreal.AnimPoseEvaluationOptions()
O.set_editor_property('optional_skeletal_mesh', unreal.load_asset('/Game/Cartoonyoungboy/Mesh/SM_cartoon_young_boy'))
def ang(a, b): return round(math.degrees(math.acos(max(-1, min(1, a.dot(b) / a.length() / b.length())))))
for path in ('/Game/TimeGame/Characters/Kid/AS_Kid_Walk', '/Game/Cartoonyoungboy/Demo/Animations/AS_MM_Walk_InPlace', '/Game/Cartoonyoungboy/Demo/Animations/AS_MM_Walk_Fwd'):
    a = unreal.load_asset(path)
    if not a: print('no', path); continue
    L = a.get_play_length(); print(path.split('/')[-1], 'len', round(L, 2))
    for i in range(12):
        q = X.get_anim_pose_at_time(a, L * i / 12, O); p = lambda b: X.get_bone_pose(q, b, WS).translation
        out = []
        for s in 'lr':
            h, k, f, t = p('thigh_' + s), p('calf_' + s), p('foot_' + s), p('ball_' + s)
            out.append((s, 'kneeBend', ang(k - h, f - k), 'knee', [round(v) for v in k.to_tuple()], 'foot', [round(v) for v in f.to_tuple()], 'toe', [round(v) for v in t.to_tuple()]))
        print(i, out)

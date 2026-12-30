import unreal
X = unreal.AnimPoseExtensions; WS = unreal.AnimPoseSpaces.WORLD; A = '/Game/Cartoonyoungboy/Demo/Animations/AS_MM_'
for n in ('Walk_InPlace', 'Run_Fwd'):
    a = unreal.load_asset(A + n); L = a.get_play_length(); prev = None; v = []
    for i in range(0, 61):
        p = X.get_anim_pose_at_time(a, min(L * i / 60, L - .001), unreal.AnimPoseEvaluationOptions()); g = lambda b: X.get_bone_pose(p, b, WS).translation
        fl, fr, pe = g('ball_l'), g('ball_r'), g('pelvis')
        if prev:
            for c, q in ((fl, prev[0]), (fr, prev[1])):
                if c.z < 4 and q.z < 4: v.append(-(c.y - q.y) / (L / 60))
        prev = (fl, fr)
        if i % 10 == 0: print(n, i, 'pelvis', [round(x, 1) for x in pe.to_tuple()], 'ball z', round(fl.z, 1), round(fr.z, 1), 'y', round(fl.y), round(fr.y))
    v.sort(); print(n, 'ground speed raw cm/s', v and round(v[len(v)//2]), len(v))

import pathlib
p = pathlib.Path(__file__).resolve().parent / 'straight_back.py'; s = p.read_text(encoding='utf8')
def rep(old, new):
    global s
    assert s.count(old) == 1, old; s = s.replace(old, new)
# the chest goes back and the upper back rounds a little
rep('want = [-2.0, -2.0, 0.0, 2.0, neck]', 'want = [-2.0, -1.0, 4.0, 9.0, neck]')
# shoulders roll forward; the arms keep hanging the way they did
rep("            k = keys.setdefault(b, ([], [])); k[0].append(t.translation); k[1].append(unreal.Quat(*local))\n", """            if b.endswith('Shoulder'):
                side = 1 if b.startswith('Left') else -1; arm = b.replace('Shoulder', 'Arm')
                d = X.get_bone_pose(q, arm, WS).translation - X.get_bone_pose(q, b, WS).translation
                h = side * max(0.0, math.radians(10) - math.atan2(d.y, abs(d.x))) / 2
                turned = qm((0, 0, math.sin(h), math.cos(h)), old[b])
                local = qm(qi(new[parents[b]]), turned)
                ka = keys.setdefault(arm, ([], [])); ka[0].append(X.get_bone_pose(q, arm, LS).translation)
                ka[1].append(unreal.Quat(*qm(qi(turned), Q(X.get_bone_pose(q, arm, WS)))))
            k = keys.setdefault(b, ([], [])); k[0].append(t.translation); k[1].append(unreal.Quat(*local))
""")
p.write_text(s, encoding='utf8')

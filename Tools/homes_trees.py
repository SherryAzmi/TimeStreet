import unreal
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
A = EAS.get_all_level_actors()
hb = [(h.get_actor_label(),) + h.get_actor_bounds(False) for h in A if h.get_actor_label().startswith('Home_')] + [('SHELL', unreal.Vector(-9010, 3345, 380), unreal.Vector(935, 1160, 380))]
for a in A:
    if a.get_actor_label().startswith('Beech'):
        o, e = a.get_actor_bounds(False); L = a.get_actor_location()
        for n, c, x in hb:
            if abs(o.x - c.x) < x.x + 60 and abs(o.y - c.y) < x.y + 60: print('TRUNK IN/NEAR', a.get_actor_label(), n, L, o)
print('done')

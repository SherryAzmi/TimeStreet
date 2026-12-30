import unreal
A = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
for a in A:
    o, e = a.get_actor_bounds(False)
    n = a.get_actor_label()
    if isinstance(a, unreal.StaticMeshActor) and -9900 < o.x < -7900 and 2100 < o.y < 4600 and any(k in n.lower() for k in ('ceil', 'wall', 'window', 'floor', 'roof', 'glass')):
        c = a.static_mesh_component; print(n, [round(v) for v in o.to_tuple()], [round(v) for v in e.to_tuple()], [m.get_name() if m else None for m in c.get_materials()][:2])

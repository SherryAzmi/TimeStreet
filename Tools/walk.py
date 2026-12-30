import unreal
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
V = unreal.Vector
ignore = [a for a in EAS.get_all_level_actors() if isinstance(a, unreal.TSDoor)]
doors = len(ignore)
def sweep(name, pts):
    bad = 0
    for a, b in zip(pts, pts[1:]):
        h = unreal.SystemLibrary.capsule_trace_single_by_profile(W, V(a[0], a[1], 112), V(b[0], b[1], 112), 34, 86, 'Pawn', False, ignore, unreal.DrawDebugTrace.NONE, True)
        if h:
            t = h.to_tuple(); hit = t[9]
            print(name, a, '->', b, 'BLOCKED by', hit.get_actor_label() if hit else t[:3]); bad += 1
    if not bad: print(name, 'clear')
print('door actors in level:', doors, [(d.get_actor_label(), d.get_actor_location()) for d in ignore])
sweep('bed to front gap', [(-8240,2650), (-9050,2795), (-9450,2795), (-9700,3200), (-10150,3200)])
sweep('house to crossing button', [(-10150,3200), (-10200,2000), (-10300,1500), (-10560,1380)])
sweep('sidewalk to father', [(-10300,1500), (-10320,900), (-10380,760)])
sweep('crosswalk', [(-10600,600), (-12750,600)])

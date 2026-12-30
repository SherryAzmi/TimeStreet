import time, drv
H = """import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
GS = unreal.GameplayStatics
doors = GS.get_all_actors_of_class(w, unreal.TSDoor)
def blocked(d):
    p = d.get_actor_location()
    return unreal.SystemLibrary.capsule_trace_single_by_profile(w, unreal.Vector(p.x-90, p.y+50, 112), unreal.Vector(p.x+90, p.y+50, 112), 34, 86, 'Pawn', False, [], unreal.DrawDebugTrace.NONE, True) is not None
"""
drv.run(open('sim_stop.py').read()); time.sleep(3); drv.run(open('sim_start.py').read()); time.sleep(8)
S = H + "print([(d.get_actor_label(), 'blocked' if blocked(d) else 'open') for d in doors])"
print('closed:', drv.run(S))
drv.run(H + "[d.interact(None) for d in doors]"); time.sleep(8)
print('after E:', drv.run(S))
drv.run(open('sim_stop.py').read())

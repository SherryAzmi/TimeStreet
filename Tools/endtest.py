import time, os, drv
OUT = r'C:\ohq\unreal\Shahrat\Tools\shots'
H = """import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
GS = unreal.GameplayStatics
gm = GS.get_game_mode(w)
"""
STATE = H + """pc = GS.get_player_controller(w, 0)
cm = GS.get_player_camera_manager(w, 0)
ed = GS.get_all_actors_of_class(w, unreal.TSEndingDirector)
print('state', str(gm.get_round_state()), 'ending', str(gm.get_ending()), 'cinematic actors', len(ed), 'cam', cm.get_camera_location())
"""
def shot(name):
    drv.run(H + "unreal.SystemLibrary.execute_console_command(w, 'HighResShot 960x540 filename=\"%s/%s.png\"')" % (OUT.replace('\\', '/'), name))
    time.sleep(2.5)

def ev(code):
    return drv.run(H + code)

for kind in ('clean', 'cost', 'hit'):
    drv.run("import unreal\nunreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()")
    time.sleep(8)
    print('===', kind)
    # remove the dream so the round can be driven straight away
    ev("[a.destroy_actor() for a in GS.get_all_actors_of_class(w, unreal.TSDreamDirector)]")
    ev("gi=GS.get_game_instance(w); gi.reset_progress()")
    if kind == 'hit':
        ev("gi=GS.get_game_instance(w); gi.set_editor_property('attempts_used', 2) if False else None")
        ev("gm.set_editor_property('max_attempts', 1)")
    time.sleep(6)
    ev("gm.start_round()")
    time.sleep(1)
    if kind == 'cost':
        ev("c=GS.get_all_actors_of_class(w, unreal.TSStoryCar)[0]; c.set_actor_location_and_rotation(unreal.Vector(-11185,1500,0), unreal.Rotator(pitch=0,yaw=-90,roll=0), False, True)")
        ev("[a.set_actor_location(unreal.Vector(-11185,1100,60), False, True) for a in GS.get_all_actors_of_class(w, unreal.StaticMeshActor) if a.get_actor_label()=='Bin_1']")
        time.sleep(1.5)
    if kind == 'hit':
        ev("f=[a for a in GS.get_all_actors_of_class(w, unreal.TSStoryCharacter) if 'Father' in [str(t) for t in a.tags]][0]; f.set_actor_location(unreal.Vector(-11185,560,90), False, True); f.knockdown(unreal.Vector(0,-600,250))")
    if kind == 'clean': ev("gm.win_round(True)")
    elif kind == 'cost': ev("gm.win_round(False)")
    else: ev("gm.fail_round(unreal.Text('The car hit your father.'))")
    time.sleep(3)
    print(drv.run(STATE))
    shot('end_%s_a' % kind)
    time.sleep(14)
    shot('end_%s_b' % kind)
    print(drv.run(STATE))
    ev("gi=GS.get_game_instance(w); gi.reset_progress()")
    drv.run("import unreal\nunreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()")
    time.sleep(5)
for f in sorted(os.listdir(OUT)):
    if f.startswith('end_'): print(f)

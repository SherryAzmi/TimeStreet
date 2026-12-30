import time, drv
print(drv.run("import unreal\nprint(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name())"))
drv.run("import unreal\nunreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()")
time.sleep(6)
S = """import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
GS = unreal.GameplayStatics
gm = GS.get_game_mode(w)
p = GS.get_player_pawn(w, 0)

print('gm=%s state=%s t=%.1f pawn=%s loc=%s dream=%s locked=%s' % (gm.get_class().get_name(), gm.get_round_state(), gm.get_elapsed(), p.get_class().get_name() if p else None, p.get_actor_location() if p else None, p.get_editor_property("camera").get_world_location() if p else None, None))
"""
for i in range(16):
    print(drv.run(S)[:300]); time.sleep(3)
drv.run("import unreal\nunreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()")

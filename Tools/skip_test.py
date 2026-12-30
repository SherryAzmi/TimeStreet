import time, os, glob, shutil, drv
OUT = r'C:\ohq\unreal\Shahrat\Tools\shots'
SS = r'C:\ohq\unreal\Shahrat\Saved\Screenshots\WindowsEditor'
H = """import unreal
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world()
GS = unreal.GameplayStatics
gm = GS.get_game_mode(w)
pc = GS.get_player_controller(w, 0)
dd = GS.get_all_actors_of_class(w, unreal.TSDreamDirector)[0]
"""
def ev(code):
    r = drv.run(H + code)
    if r: print('   ', r[:300])
    return r
def ed(code): return drv.run('import unreal\n' + code)
def shot(name):
    before = set(glob.glob(SS + r'\*.png'))
    ev("unreal.SystemLibrary.execute_console_command(w, 'Shot showui')")
    for i in range(30):
        time.sleep(0.4)
        new = set(glob.glob(SS + r'\*.png')) - before
        if new:
            time.sleep(1.0); shutil.copy(sorted(new)[-1], os.path.join(OUT, 'sk_%s.png' % name)); print('  shot', name); return
    print('  NO SHOT', name)

ed("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()")
time.sleep(3)
ev("gi=GS.get_game_instance(w); gi.reset_progress()")
time.sleep(7); shot('dream_attempt1')
ev("print('can skip on attempt 1:', dd.get_editor_property('always_skippable'))")
ev("pc.input_key(unreal.InputKeyParams(unreal.Key('SpaceBar'), unreal.InputEvent.IE_PRESSED, 1.0, False))")
ev("pc.input_key(unreal.InputKeyParams(unreal.Key('SpaceBar'), unreal.InputEvent.IE_RELEASED, 0.0, False))")
time.sleep(3)
ev("print('state after pressing Space:', str(gm.get_round_state()), 'elapsed %.1f' % gm.get_elapsed())")
for i in range(40):
    time.sleep(1.0)
    if 'RUNNING' in drv.run(H + "print(str(gm.get_round_state()))"): break
print('round running after', i + 1, 's')
ed("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()")

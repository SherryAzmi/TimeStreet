import time, os, sys, drv
OUT = r'C:\ohq\unreal\Shahrat\Tools\shots'
H = """import unreal
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world()
GS = unreal.GameplayStatics
gm = GS.get_game_mode(w)
pc = GS.get_player_controller(w, 0)
pawn = GS.get_player_pawn(w, 0)
def actor(label):
    return [a for a in GS.get_all_actors_of_class(w, unreal.Actor) if a.get_actor_label() == label][0]
"""
def ev(code):
    r = drv.run(H + code)
    if r and 'ERR' in r: print('   ', r[:400])
    return r
def ed(code): return drv.run('import unreal\n' + code)
def shot(name):
    p = os.path.join(OUT, name + '.png')
    if os.path.exists(p): os.remove(p)
    ev("unreal.SystemLibrary.execute_console_command(w, 'HighResShot 960x540 filename=\"%s\"')" % p.replace('\\', '/'))
    for i in range(40):
        time.sleep(0.4)
        if os.path.exists(p): time.sleep(0.8); return True
    return False
def look(frm, to):
    ev("f=unreal.Vector(%f,%f,%f); t=unreal.Vector(%f,%f,%f)\n"
       "pawn.set_actor_location(unreal.Vector(f.x, f.y, f.z-64), False, True)\n"
       "pc.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(f, t))" % tuple(frm + to))
def elapsed():
    r = drv.run(H + "print('%.2f' % gm.get_elapsed(), str(gm.get_round_state()).split('.')[-1].split(':')[0])").split()
    return float(r[0]) if r else -1, (r[1] if len(r) > 1 else '')
def wait_until(t):
    while True:
        e, st = elapsed()
        if e >= t or st in ('FAILED', 'GAME_OVER', 'WON'): return e, st
        time.sleep(0.3)

ed("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()")
time.sleep(4)
ev("gi=GS.get_game_instance(w); gi.reset_progress()")
for i in range(60):
    time.sleep(1.5)
    if 'RUNNING' in drv.run(H + "print(str(gm.get_round_state()))"): break
ev("sd=GS.get_all_actors_of_class(w, unreal.TSScenarioDirector)[0]; sd.set_editor_property('accident_green_at', 40.0)")
ev("gm.start_round()")      # restart the round so the scenario uses the shortened timeline
print('timeline started')
look((-10100, 1300, 210), (-11000, 700, 60))
for name, t in (('ac_1_balloon', 31.0), ('ac_2_running', 32.8), ('ac_3_down', 36.0), ('ac_4_hit', 41.0)):
    e, st = wait_until(t)
    ok = shot(name)
    print(name, 'at', round(e, 1), st, 'shot' if ok else 'NO SHOT')
    if name == 'ac_3_down':
        look((-10700, 1500, 250), (-11185, 560, 40))
ed("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()")

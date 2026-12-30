import time, os, drv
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
    if r: print('   ', r[:500])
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
def look_at(label, dx, dy, dz, tz=90):
    ev("a=actor('%s'); l=a.get_actor_location(); f=unreal.Vector(l.x+%f, l.y+%f, l.z+%f); t=unreal.Vector(l.x, l.y, l.z+%f - 90)\n"
       "pawn.set_actor_location(unreal.Vector(f.x, f.y, f.z-64), False, True)\n"
       "pc.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(f, t))" % (label, dx, dy, dz, tz))
def elapsed():
    r = drv.run(H + "print('%.2f' % gm.get_elapsed(), str(gm.get_round_state()).split('.')[-1].split(':')[0])").split()
    return (float(r[0]) if r else -1), (r[1] if len(r) > 1 else '')
def wait(t):
    while True:
        e, st = elapsed()
        if (st == 'RUNNING' and e >= t) or st in ('FAILED', 'GAME_OVER', 'WON'): return e, st
        time.sleep(0.2)

ed("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()")
time.sleep(4)
ev("gi=GS.get_game_instance(w); gi.reset_progress(); sd=GS.get_all_actors_of_class(w, unreal.TSScenarioDirector)[0]; sd.set_editor_property('accident_green_at', 40.0)")
for i in range(80):
    time.sleep(1)
    if 'RUNNING' in drv.run(H + "print(str(gm.get_round_state()))"): break
print('round running')
steps = [
    (2.0, 'mn_1_passerby_walks', 'Passerby', (-330, 0, 170)),
    (5.5, 'mn_2_waiting_idle', 'Waiting_E2', (-300, -120, 170)),
    (33.0, 'mn_3_father_runs', 'Father', (-380, 150, 170)),
    (36.0, 'mn_4_father_down', 'Father', (-380, 150, 200)),
    (43.8, 'mn_5_after_hit', 'Father', (-600, 200, 260)),
]
for t, name, label, off in steps:
    e, st = wait(t)
    look_at(label, *off)
    time.sleep(0.8)
    ok = shot(name)
    print('%s: round time %.1f (%s) %s' % (name, e, st, 'ok' if ok else 'NO SHOT'))
    ev("a=actor('%s'); print('   state', str(a.get_char_state()), a.get_actor_location())" % label)
ed("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()")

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
    return r
def ed(code): return drv.run('import unreal\n' + code)
def shot(name):
    p = os.path.join(OUT, name + '.png')
    if os.path.exists(p): os.remove(p)
    ev("unreal.SystemLibrary.execute_console_command(w, 'HighResShot 800x450 filename=\"%s\"')" % p.replace('\\', '/'))
    for i in range(40):
        time.sleep(0.3)
        if os.path.exists(p): time.sleep(0.5); return
def cam(frm, to):
    ev("f=unreal.Vector(%f,%f,%f); t=unreal.Vector(%f,%f,%f)\npawn.set_actor_location(unreal.Vector(f.x, f.y, f.z-64), False, True)\npc.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(f, t))" % tuple(frm + to))
def elapsed():
    r = drv.run(H + "print('%.3f' % gm.get_elapsed(), str(gm.get_round_state()).split('.')[-1].split(':')[0])").split()
    return (float(r[0]) if r else -1), (r[1] if len(r) > 1 else '')
def wait(t):
    while True:
        e, st = elapsed()
        if (st == 'RUNNING' and e >= t) or st in ('FAILED', 'GAME_OVER', 'WON'): return e
        time.sleep(0.1)
def trace(label, t0, t1, axis):
    pts = []
    wait(t0)
    while True:
        r = drv.run(H + "a=actor('%s'); l=a.get_actor_location(); print('%%.3f' %% gm.get_elapsed(), l.x, l.y, str(a.get_char_state()).split('.')[-1].split(':')[0])" % label).split()
        if len(r) >= 4:
            pts.append((float(r[0]), float(r[1]), float(r[2]), r[3]))
            if pts[-1][0] >= t1: break
        time.sleep(0.02)
    moving = [p for p in pts if p[3] in ('WALKING', 'RUNNING')]
    ds = [(moving[i + 1][0] - moving[i][0], (moving[i + 1][1] - moving[i][1]) if axis == 'x' else (moving[i + 1][2] - moving[i][2])) for i in range(len(moving) - 1)]
    steps = [d for dt, d in ds if dt > 0.01]
    back = min(steps) if steps else 0
    if len(moving) > 2:
        spd = abs((moving[-1][1] - moving[0][1]) if axis == 'x' else (moving[-1][2] - moving[0][2])) / max(0.01, moving[-1][0] - moving[0][0])
    else: spd = 0
    print('%s: %d samples while moving, average speed %.0f cm/s, largest single step %.1f cm, smallest step %.1f cm (a negative number would mean he jumped backwards)' % (label, len(moving), spd, max(steps) if steps else 0, back))

ed("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()")
time.sleep(4)
ev("gi=GS.get_game_instance(w); gi.reset_progress(); sd=GS.get_all_actors_of_class(w, unreal.TSScenarioDirector)[0]; sd.set_editor_property('accident_green_at', 40.0)")
for i in range(80):
    time.sleep(1)
    if 'RUNNING' in drv.run(H + "print(str(gm.get_round_state()))"): break
# passerby: starts crossing as soon as the walk light shows
cam((-11000, 100, 190), (-11000, 870, 100))
trace('Passerby', 1.0, 3.2, 'x')
# father: runs after the balloon at about 32 s
cam((-10800, 100, 190), (-10800, 660, 100))
trace('Father', 32.0, 33.8, 'x')
for k in range(4):
    wait(32.2 + 0.35 * k); shot('mv_run_%d' % k)
ed("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()")

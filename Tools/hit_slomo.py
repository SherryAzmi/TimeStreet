import time, os, drv
OUT = r'C:\ohq\unreal\Shahrat\Tools\shots'
H = """import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
GS = unreal.GameplayStatics
gm = GS.get_game_mode(w)
pc = GS.get_player_controller(w, 0)
pawn = GS.get_player_pawn(w, 0)
def actor(label):
    return [a for a in GS.get_all_actors_of_class(w, unreal.Actor) if a.get_actor_label() == label][0]
"""
def ev(code): return drv.run(H + code)
def ed(code): return drv.run('import unreal\n' + code)
def shot(name):
    p = os.path.join(OUT, name + '.png')
    if os.path.exists(p): os.remove(p)
    ev("unreal.SystemLibrary.execute_console_command(w, 'HighResShot 800x450 filename=\"%s\"')" % p.replace('\\', '/'))
    for i in range(40):
        time.sleep(0.25)
        if os.path.exists(p): time.sleep(0.3); return True
    return False
def cam(frm, to):
    ev("f=unreal.Vector(%f,%f,%f); t=unreal.Vector(%f,%f,%f)\npawn.set_actor_location(unreal.Vector(f.x, f.y, f.z-64), False, True)\npc.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(f, t))" % tuple(frm + to))
SAMPLE = H + """f = actor('Father'); c = actor('StoryCar'); fl = f.get_actor_location(); cl = c.get_actor_location()
print('%.2f' % gm.get_elapsed(), str(f.get_char_state()).split('.')[-1].split(':')[0], 'father %.0f %.0f %.0f' % (fl.x, fl.y, fl.z), 'car y %.0f v %.0f' % (cl.y, c.get_speed()), str(gm.get_round_state()).split('.')[-1].split(':')[0])"""

ed("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()")
time.sleep(4)
ev("gi=GS.get_game_instance(w); gi.reset_progress(); sd=GS.get_all_actors_of_class(w, unreal.TSScenarioDirector)[0]; sd.set_editor_property('accident_green_at', 40.0)")
for i in range(80):
    time.sleep(1)
    if 'RUNNING' in drv.run(H + "print(str(gm.get_round_state()))"): break
cam((-11900, 950, 190), (-11185, 400, 40))
while True:
    r = drv.run(SAMPLE).split()
    if r and float(r[0]) >= 41.9: break
    time.sleep(0.2)
ev("unreal.SystemLibrary.execute_console_command(w, 'slomo 0.2')")
rows = []; n = 0
t_hit = None
while True:
    r = drv.run(SAMPLE)
    if not r: continue
    rows.append(r)
    p = r.split()
    if p[1] == 'KNOCKED_DOWN' and t_hit is None: t_hit = len(rows)
    if n % 10 == 0 and float(p[0]) > 42.25:
        shot('hs_%02d' % (n // 10))
    n += 1
    if t_hit is not None and len(rows) > t_hit + 130: break
    if len(rows) > 420: break
ev("unreal.SystemLibrary.execute_console_command(w, 'slomo 1')")
print('samples', len(rows), 'knocked at', t_hit)
for r in rows[max(0, (t_hit or 0) - 3):][::6]: print(r)
ed("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()")

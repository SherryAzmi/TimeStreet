import time, drv
H = """import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
GS = unreal.GameplayStatics
gm = GS.get_game_mode(w)
def actor(label):
    return [a for a in GS.get_all_actors_of_class(w, unreal.Actor) if a.get_actor_label() == label][0]
"""
def ed(code): return drv.run('import unreal\n' + code)
ed("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()")
time.sleep(4)
drv.run(H + "gi=GS.get_game_instance(w); gi.reset_progress(); sd=GS.get_all_actors_of_class(w, unreal.TSScenarioDirector)[0]; sd.set_editor_property('accident_green_at', 40.0)")
for i in range(80):
    time.sleep(1)
    if 'RUNNING' in drv.run(H + "print(str(gm.get_round_state()))"): break
code = H + """f = actor('Father'); c = actor('Car'.replace('Car', 'StoryCar')); m = f.get_editor_property('mesh')
hp = m.get_socket_location('Hips'); fl = f.get_actor_location(); cl = c.get_actor_location(); ml = m.get_world_location()
print('%.3f' % gm.get_elapsed(), str(f.get_char_state()).split('.')[-1].split(':')[0], 'actor %.0f %.0f %.0f' % (fl.x, fl.y, fl.z), 'mesh %.0f %.0f %.0f' % (ml.x, ml.y, ml.z), 'hips %.0f %.0f %.0f' % (hp.x, hp.y, hp.z), 'car %.0f' % cl.y, 'v %.0f' % c.get_speed())"""
rows = []
t_end = 45.5
while True:
    r = drv.run(code)
    if r:
        rows.append(r)
        try:
            if float(r.split()[0]) > t_end: break
        except Exception: pass
    st = rows[-1].split()[0] if rows else '0'
    if 'FAILED' in drv.run(H + "print(str(gm.get_round_state()))") and len(rows) > 5: pass
    time.sleep(0.01)
    if len(rows) > 800: break
print("first:", rows[:2]); print("last:", rows[-2:])
start = next((i for i, r in enumerate(rows) if r.split()[1] == 'KNOCKED_DOWN'), None)
print('samples', len(rows), 'knocked down at sample', start)
if start is not None:
    for r in rows[max(0, start - 6): start + 40]: print(r)
ed("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()")

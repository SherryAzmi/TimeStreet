import time, drv
H = """import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
GS = unreal.GameplayStatics
gm = GS.get_game_mode(w)
def actor(label):
    return [a for a in GS.get_all_actors_of_class(w, unreal.Actor) if a.get_actor_label() == label][0]
"""
def ev(code): return drv.run(H + code)
def ed(code): return drv.run('import unreal\n' + code)
# 2) play and measure how much his chest and head move while he lies in the road
ed("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()")
time.sleep(4)
ev("gi=GS.get_game_instance(w); gi.reset_progress(); sd=GS.get_all_actors_of_class(w, unreal.TSScenarioDirector)[0]; sd.set_editor_property('accident_green_at', 100.0)")
for i in range(80):
    time.sleep(1)
    if 'RUNNING' in drv.run(H + "print(str(gm.get_round_state()))"): break
SAMPLE = H + """f = actor('Father'); m = f.get_editor_property('mesh')
c = m.get_socket_location('Spine2'); h = m.get_socket_location('Head'); hp = m.get_socket_location('Hips')
print('%.2f' % gm.get_elapsed(), str(f.get_char_state()).split('.')[-1].split(':')[0], '%.2f %.2f %.2f' % (c.x, c.y, c.z), '%.2f %.2f %.2f' % (h.x, h.y, h.z), '%.2f' % hp.z)"""
# the father runs at (100 - 9 - 1.2) = about 89.8 s, falls about 1.7 s later, lies for ~7 s after the fall animation
while True:
    r = drv.run(SAMPLE).split()
    if r and float(r[0]) >= 97.0: break
    time.sleep(0.2)
rows = []
t_end = 100.4
while True:
    r = drv.run(SAMPLE).split()
    if len(r) >= 8:
        rows.append((float(r[0]), r[1], [float(x) for x in r[2:9]]))
        if rows[-1][0] >= t_end: break
    time.sleep(0.03)
lying = [x for x in rows if x[1] == 'FALLEN']
print('samples while he is lying:', len(lying), 'from %.1f to %.1f s' % (lying[0][0], lying[-1][0]) if lying else '')
if lying:
    names = ['chest x', 'chest y', 'chest z', 'head x', 'head y', 'head z', 'hips z']
    for i, n in enumerate(names):
        vals = [x[2][i] for x in lying]
        print('  %-8s moves between %.2f and %.2f  (range %.2f cm)' % (n, min(vals), max(vals), max(vals) - min(vals)))
ed("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()")

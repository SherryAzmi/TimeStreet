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
    if r: print('   ', r[:400])
    return r
def ed(code): return drv.run('import unreal\n' + code)
def shot(name):
    p = os.path.join(OUT, name + '.png')
    if os.path.exists(p): os.remove(p)
    ev("unreal.SystemLibrary.execute_console_command(w, 'HighResShot 960x540 filename=\"%s\"')" % p.replace('\\', '/'))
    for i in range(40):
        time.sleep(0.4)
        if os.path.exists(p): time.sleep(0.8); print('  shot', name); return
    print('  NO SHOT', name)
def look(frm, to):
    ev("f=unreal.Vector(%f,%f,%f); t=unreal.Vector(%f,%f,%f)\n"
       "pawn.set_actor_location(unreal.Vector(f.x, f.y, f.z-64), False, True)\n"
       "pc.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(f, t))" % tuple(frm + to))

ed("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()")
time.sleep(4)
ev("gi=GS.get_game_instance(w); gi.reset_progress()")
for i in range(60):
    time.sleep(1.5)
    r = drv.run(H + "print(str(gm.get_round_state()))")
    if 'RUNNING' in r: break
print('running after', i)
ev("gm.set_editor_property('round_seconds', 3000.0)")
ev("b=actor('Boy'); print('shoe comps', len(b.get_components_by_class(unreal.SkeletalMeshComponent)), 'balloon', actor('Balloon').get_actor_location())")
hand = drv.run(H + "m=actor('Boy').get_editor_property('mesh'); h=m.get_socket_location('hand_l'); print(h.x, h.y, h.z)").split()
hx, hy, hz = [float(v) for v in hand[:3]]
print('hand at', hx, hy, hz)
views = {
    'hq_front': [[hx - 120, hy - 30, hz + 95], [hx, hy, hz + 15]],
    'hq_front2': [[hx - 70, hy + 25, hz + 70], [hx, hy, hz + 10]],
    'hq_wide': [[hx - 230, hy + 60, hz + 85], [hx + 10, hy - 5, hz + 40]],
}
for name, (frm, to) in views.items():
    look(frm, to); time.sleep(1.2); shot(name)
ed("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()")

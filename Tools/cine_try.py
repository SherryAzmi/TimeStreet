"""Try 2: button cut, glide back, save, walk out, hit. Logs view target, camera and the walking man's distance."""
from cine_lib import *
MAN = """c = GS.get_player_camera_manager(w, 0).get_camera_location()
P = [a for a in GS.get_all_actors_of_class(w, unreal.TSStoryCharacter) if a.get_actor_label().startswith('Passerby')]
print('t=%.1f' % gm.get_elapsed(), pc.get_view_target().get_class().get_name(), 'cam', [round(v) for v in c.to_tuple()], 'step', one(unreal.TSScenarioDirector).get_walk_step(), 'hit', one(unreal.TSScenarioDirector).was_father_hit(), 'man', [(str(a.get_char_state()).split('.')[-1][:8], round(a.get_actor_location().x), round(a.get_actor_location().y), round((a.get_actor_location() - c).length())) for a in P])
"""
play(); time.sleep(2)
ev("""gi = GS.get_game_instance(w); gi.reset_progress(); gi.set_editor_property('attempts_used', 1); gm.start_round()
b = [a for a in GS.get_all_actors_of_class(w, unreal.TSCrosswalkButton) if a.get_actor_label().endswith('_E')][0]; p = pc.get_controlled_pawn()
p.set_actor_location(b.get_actor_location() + unreal.Vector(250, -150, -20), False, True)
pc.set_control_rotation((b.get_actor_location() - p.get_actor_location()).rotation())""")
time.sleep(1.5); shot('c0')
ev("b = [a for a in GS.get_all_actors_of_class(w, unreal.TSCrosswalkButton) if a.get_actor_label().endswith('_E')][0]; b.interact(pc.get_controlled_pawn())")
e = time.time() + 62; taken = set(); near = 1e9
while time.time() < e:
    r = drv.run(H + MAN); print(r)
    if 'CameraActor' in r and 'cut' not in taken: taken.add('cut'); time.sleep(1.2); shot('c1_cut')
    for s in (3, 5, 6):
        if 'step %d ' % s in r and s not in taken: taken.add(s); shot('c2_step%d' % s)
    if 'hit True' in r: shot('c3_hit'); time.sleep(1.5); shot('c4_after'); break
    time.sleep(.35)
stop()

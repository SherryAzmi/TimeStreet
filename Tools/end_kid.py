"""Ending with the kid: numbers only, plus Dad-only colour check. No pictures of the kid."""
from cine_lib import *
Q = """ed_ = one(unreal.TSScenarioDirector); b = ed_.boy; m = b.get_editor_property('mesh'); f = ed_.father.get_editor_property('mesh'); bl = one(unreal.TSBalloon)
s = lambda n: [round(v) for v in m.get_socket_location(n).to_tuple()]
r = bl.get_actor_rotation()
print('w=%.1f' % GS.get_time_seconds(w), m.get_editor_property('skeletal_mesh_asset').get_name(), 'scale %.2f' % m.relative_scale3d.z, 'actor', [round(v) for v in b.get_actor_location().to_tuple()], 'yaw %d' % b.get_actor_rotation().yaw, 'head', s('head'), 'hand', s('hand_l'), 'balloon', [round(v) for v in bl.get_actor_location().to_tuple()], 'tilt %d %d' % (r.pitch, r.roll), 'pelvis', s('pelvis'), 'feet', s('foot_l'), s('foot_r'), 'dadhand', [round(v) for v in f.get_socket_location('RightHand').to_tuple()], f.get_material(0).get_name())"""
play(); time.sleep(2)
ev("""gi = GS.get_game_instance(w); gi.reset_progress()
sd = one(unreal.TSScenarioDirector); sd.set_editor_property('accident_green_at', 14.0); sd.set_editor_property('fate_delay', 6.0)
gm.set_editor_property('max_attempts', 1); gi.set_editor_property('told_love', True); gm.start_round()""")
e = time.time() + 80
while time.time() < e and now() < 56:
    r = drv.run(H + Q)
    if 'cartoon' in r: print(r)
    time.sleep(1.5)
stop()

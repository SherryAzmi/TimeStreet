"""Try 3's talk: choices on screen, replies, save."""
from cine_lib import *
S = "sd = one(unreal.TSScenarioDirector); print('t=%.1f' % gm.get_elapsed(), 'talking', sd.is_talking(), 'step', sd.get_walk_step(), 'hit', sd.was_father_hit(), pc.get_view_target().get_class().get_name(), '|', str(sd.get_talk_text()).replace(chr(10), ' / '), '|', str(gm.get_center_message())[:60])"
play(); time.sleep(2)
ev("""gi = GS.get_game_instance(w); gi.reset_progress(); gi.set_editor_property('attempts_used', 2); gm.start_round()
sd = one(unreal.TSScenarioDirector); p = pc.get_controlled_pawn()
p.set_actor_location(sd.father.get_actor_location() + unreal.Vector(-170, 120, 0), False, True); pc.set_control_rotation(unreal.Rotator(pitch=0, yaw=-35, roll=0))""")
time.sleep(1); ev("sd = one(unreal.TSScenarioDirector); sd.father.interact(pc.get_controlled_pawn())")
time.sleep(1.6); ev(S); shot('k0_ask')
for i in range(3):
    ev("one(unreal.TSScenarioDirector).choose_talk(0)"); time.sleep(1.1)
    if i == 0: shot('k1_reply')
    for q in range(20):
        if '[1]' in drv.run(H + S) or 'talking False' in drv.run(H + S): break
        time.sleep(.3)
    ev(S)
e = time.time() + 42; seen = set(); last = ''
while time.time() < e:
    r = drv.run(H + S)
    if r[7:] != last: print(r)
    last = r[7:]
    for s in (3, 7, 8):
        if 'step %d ' % s in r and s not in seen: seen.add(s); shot('k2_step%d' % s)
    if 'hit True' in r: time.sleep(1); shot('k3_hit'); break
    time.sleep(.4)
stop()

"""Talk with Dad, the save and twist, then the short second try (shots/dr_t_*.png)."""
import time, glob, os, shutil, drv
src = open('dream_test.py', encoding='utf8').read()
exec(src[:src.index("for f in glob.glob(OUT")].replace('import time, os, glob, shutil, drv', ''))
STATE = """sd = one(unreal.TSScenarioDirector); f = sd.father
print('t=%.1f' % gm.get_elapsed(), str(gm.get_round_state()).split('.')[-1], 'talking', sd.is_talking(), 'phase', str(sd.get_phase()).split('.')[-1], 'hit', sd.was_father_hit(), '|', str(gm.get_center_message()).replace(chr(10), ' / '))"""
def wait(s):
    end = now() + s
    while 0 <= now() < end: time.sleep(0.2)
ed("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()")
for i in range(40):
    time.sleep(0.5)
    if now() >= 0: break
time.sleep(3)
ev("GS.get_game_instance(w).reset_progress(); gm.start_round()")
wait(2)
ev("""sd = one(unreal.TSScenarioDirector); p = pc.get_controlled_pawn()
p.set_actor_location(sd.father.get_actor_location() + unreal.Vector(-170, 120, 0), False, True)
pc.set_control_rotation(unreal.Rotator(pitch=0, yaw=-35, roll=0))""")
wait(1); shot('t_0_mark')
ev("sd = one(unreal.TSScenarioDirector); sd.father.interact(pc.get_controlled_pawn())")
wait(1); ev(STATE); shot('t_1_talk')
ev("one(unreal.TSScenarioDirector).choose_talk(0)"); wait(1); shot('t_2_reply')
wait(2.5); ev("one(unreal.TSScenarioDirector).choose_talk(1)"); wait(3.5)
ev("one(unreal.TSScenarioDirector).choose_talk(1)"); wait(3.2); ev(STATE); shot('t_3_saved')
wait(2.5); shot('t_4_wait')
wait(1.5); shot('t_5_car')
wait(2); ev(STATE)
# the level reloads for the second try
time.sleep(5)
for i in range(60):
    time.sleep(0.2)
    if now() >= 0: break
wait(2.0); shot('t_6_flash')
wait(6.0); ev(STATE); ev("print(pc.get_controlled_pawn().get_actor_location())"); shot('t_7_door')
ev("GS.get_game_instance(w).reset_progress()")
ed("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()")

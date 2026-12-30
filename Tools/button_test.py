"""Try 2: the goal, the marked button, the red-light cutscene and the save (shots/dr_b_*.png)."""
import time, glob, os, shutil, drv
src = open('dream_test.py', encoding='utf8').read()
exec(src[:src.index("for f in glob.glob(OUT")].replace('import time, os, glob, shutil, drv', ''))
def wait(s):
    end = now() + s
    while 0 <= now() < end: time.sleep(0.2)
ed("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()")
for i in range(40):
    time.sleep(0.5)
    if now() >= 0: break
time.sleep(3)
ev("""gi = GS.get_game_instance(w); gi.reset_progress()
try: gi.set_editor_property('attempts_used', 1)
except Exception as e: print('cannot set attempts', e)
gm.start_round()""")
wait(1)
ev("""b = [a for a in GS.get_all_actors_of_class(w, unreal.TSCrosswalkButton) if a.get_actor_label().endswith('_E')][0]; p = pc.get_controlled_pawn()
p.set_actor_location(b.get_actor_location() + unreal.Vector(250, -150, -20), False, True)
pc.set_control_rotation((b.get_actor_location() - p.get_actor_location()).rotation())""")
wait(1.5); shot('b_0_goal')
ev("b = [a for a in GS.get_all_actors_of_class(w, unreal.TSCrosswalkButton) if a.get_actor_label().endswith('_E')][0]; b.interact(pc.get_controlled_pawn())")
wait(1.0); shot('b_1_light')
wait(1.8); shot('b_2_car')
wait(1.8); shot('b_3_stopped')
wait(1.5); shot('b_4_saved')
wait(4.0); shot('b_5_wait')
wait(3.0); ev("print(str(gm.get_round_state()), str(gm.get_center_message()))")
ev("GS.get_game_instance(w).reset_progress()")
ed("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()")

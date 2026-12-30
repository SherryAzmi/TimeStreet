"""Third failed attempt, then screenshots through the whole ending (shots/dr_end_*.png)."""
import time, glob, os, shutil, drv
src = open('dream_test.py', encoding='utf8').read()
exec(src[:src.index("for f in glob.glob(OUT")].replace('import time, os, glob, shutil, drv', ''))
ed("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()")
for i in range(40):
    time.sleep(0.5)
    if now() >= 0: break
time.sleep(3)
ev("""gi = GS.get_game_instance(w); gi.reset_progress(); gi.set_editor_property('attempts_used', 2) if False else None
sd = one(unreal.TSScenarioDirector); sd.set_editor_property('accident_green_at', 14.0); sd.set_editor_property('fate_delay', 6.0)
gm.set_editor_property('max_attempts', 1); gi.set_editor_property('told_love', True); gm.start_round()""")
t0 = now()
at(t0 + 12.0, 'end_0_car_coming')
at(t0 + 13.4, 'end_0_reach')
at(t0 + 16.5, 'end_1_street')
at(t0 + 22.0, 'end_2_quote')
at(t0 + 29.0, 'end_3_walk')
at(t0 + 36.0, 'end_4_play')
at(t0 + 42.5, 'end_5_sit')
at(t0 + 45.5, 'end_5b_sit')
at(t0 + 51.5, 'end_5c_sit')
at(t0 + 54.5, 'end_5d_sit')
at(t0 + 57.5, 'end_6_last_card')
at(t0 + 63.5, 'end_6b_love')
at(t0 + 70.0, 'end_7_result')
ev("GS.get_game_instance(w).reset_progress()")
ed("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()")

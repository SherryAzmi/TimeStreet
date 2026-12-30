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
at(t0 + 71.0, 'q1')
at(t0 + 75.0, 'q2')
at(t0 + 79.0, 'q3'); at(t0 + 88.0, 'q4')
ev("GS.get_game_instance(w).reset_progress()")
ed("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()")

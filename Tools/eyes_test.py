"""Typed intro card, then screenshots while the eyes open (shots/dr_t*.png, dr_eye*.png)."""
import time, glob, os, shutil, drv
src = open('dream_test.py', encoding='utf8').read()
exec(src[:src.index("for f in glob.glob(OUT")].replace('import time, os, glob, shutil, drv', ''))
ed("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()")
for i in range(40):
    time.sleep(0.5)
    if now() >= 0: break
ev("GS.get_game_instance(w).reset_progress()")
shot('t_typing')
t0 = time.time()
while time.time() - t0 < 90:
    r = drv.run(H + "p = GS.get_player_pawn(w, 0)\nprint(p.get_component_by_class(unreal.CameraComponent).get_editor_property('relative_location').z)")
    try:
        if float(r.split()[0]) < 0: break
    except Exception: pass
    time.sleep(0.1)
print('woke after %.1f s' % (time.time() - t0))
for n in ('eye1', 'eye2', 'eye3'): shot(n)
ed("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()")

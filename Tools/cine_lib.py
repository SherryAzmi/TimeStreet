import time, glob, os, shutil, drv, sys
src = open('dream_test.py', encoding='utf8').read()
exec(src[:src.index("for f in glob.glob(OUT")].replace('import time, os, glob, shutil, drv', ''))
def play():
    ed("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()")
    for i in range(80):
        time.sleep(0.25)
        if now() >= 0: return
def stop():
    ev("GS.get_game_instance(w).reset_progress()")
    ed("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()"); time.sleep(3)
VIEW = "cm = GS.get_player_camera_manager(w, 0); L = cm.get_camera_location(); R = cm.get_camera_rotation(); vt = pc.get_view_target()\nprint('t=%.1f' % GS.get_time_seconds(w), str(gm.get_round_state()).split('.')[-1], 'cam', [round(v) for v in L.to_tuple()], 'pitch %d yaw %d' % (R.pitch, R.yaw), vt.get_class().get_name())\n"

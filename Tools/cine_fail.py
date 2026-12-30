"""Lose try 1, then watch the fade, the short second dream and the glide into try 2."""
from cine_lib import *
S = "p = pc.get_controlled_pawn(); print('w=%.1f t=%.1f' % (GS.get_time_seconds(w), gm.get_elapsed()), str(gm.get_round_state()).split('.')[-1], pc.get_view_target().get_class().get_name(), 'cam', [round(v) for v in GS.get_player_camera_manager(w, 0).get_camera_location().to_tuple()], 'tries', GS.get_game_instance(w).get_editor_property('attempts_used'))"
play(); time.sleep(2)
ev("GS.get_game_instance(w).reset_progress(); gm.start_round(); gm.fail_round(unreal.Text('Test: the car hit him.'))")
e = time.time() + 50; last = ''; n = 0; back = False
while time.time() < e:
    r = drv.run(H + S); k = r.split(' ', 2)[-1]
    if k != last: print(r)
    last = k
    if 'tries 1' in r and 'w=' in r and 'CameraActor' in r and n < 1: shot('f0_dream'); n = 1
    if 'tries 1' in r and 'cam [-9' in r or 'cam [-100' in r:
        if n < 3: shot('f%d_glide' % n); n += 1
    if 'tries 1' in r and 'RUNNING' in r and n >= 1 and 'TSPlayer' in r:
        time.sleep(1.2); shot('f9_play'); break
    time.sleep(.2)
stop()

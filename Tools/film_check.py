"""Plays one stretch, records the real audio output and every frame of Dad's body. usage: film_check.py 1|2|end"""
from cine_lib import *
mode = sys.argv[1]; secs = float(sys.argv[2])
play(); time.sleep(1.5)
REC = """import unreal
A = unreal.AudioMixerBlueprintLibrary if hasattr(unreal, 'AudioMixerBlueprintLibrary') else unreal.AudioMixerLibrary
"""
START = {'dream': 'pass', 'move': """gi.reset_progress(); gm.start_round(); p = pc.get_controlled_pawn(); p.set_actor_location(unreal.Vector(-10250, 2900, 100), False, True); pc.set_control_rotation(unreal.Rotator(0, 0, -90))""",
 '1': "gi.reset_progress(); sd.set_editor_property('accident_green_at', 24.0); gm.start_round()",
 '2': """gi.reset_progress(); gi.set_editor_property('attempts_used', 1); gm.start_round()
b = [a for a in GS.get_all_actors_of_class(w, unreal.TSCrosswalkButton) if a.get_actor_label().endswith('_E')][0]; p = pc.get_controlled_pawn()
p.set_actor_location(b.get_actor_location() + unreal.Vector(250, -150, -20), False, True); b.interact(p)""",
 'end': "gi.reset_progress(); sd.set_editor_property('accident_green_at', 14.0); gm.set_editor_property('max_attempts', 1); gi.set_editor_property('told_love', True); gm.start_round()"}[mode]
ev("gi = GS.get_game_instance(w); sd = one(unreal.TSScenarioDirector); " + START)
ev(REC + """A.start_recording_output(w, 90.0)
import builtins
f = sd = one(unreal.TSScenarioDirector).father; m = f.get_editor_property('mesh'); builtins.TSLOG = []; builtins.TSCAM = []; builtins.TSW = w
def tick(dt):
    try:
        pc_ = GS.get_player_controller(TSW, 0); P_ = pc_.get_controlled_pawn(); K_ = GS.get_player_camera_manager(TSW, 0); t_ = GS.get_time_seconds(TSW)
        if %s and (2.5 < t_ < 6 or 8 < t_ < 10): P_.add_movement_input(P_.get_actor_forward_vector(), 1.0)
        builtins.TSCAM.append((t_, K_.get_camera_location().to_tuple(), K_.get_camera_rotation().roll, P_.get_velocity().length(), P_.get_actor_location().to_tuple()))
        ti = GS.get_time_seconds(TSW); q = f.get_actor_location(); y = f.get_actor_rotation().yaw; b = f.blend()
        TSLOG.append((ti, q.x, q.y, q.z, y, str(f.get_char_state()).split('.')[-1], b.current_name(), b.num_layers(), [(m.get_socket_location(n) - q).to_tuple() for n in ('RightHand', 'LeftFoot', 'RightFoot', 'Head')]))
    except Exception as x: TSLOG.append(repr(x)[:120])
builtins.TSCB = unreal.register_slate_post_tick_callback(tick)""" % (mode == 'move'))
time.sleep(secs)
ev(REC + """import builtins, json
unreal.unregister_slate_post_tick_callback(builtins.TSCB)
A.stop_recording_output(w, unreal.AudioRecordingExportType.WAV_FILE, 'film_%s', 'C:/ohq/unreal/Shahrat/Tools/shots/')
json.dump(builtins.TSCAM, open('C:/ohq/unreal/Shahrat/Tools/shots/cam.json', 'w')); json.dump(builtins.TSLOG, open('C:/ohq/unreal/Shahrat/Tools/shots/film_%s.json', 'w'))""" % (mode, mode))
time.sleep(1); stop()
import json, math
L = json.load(open('shots/film_%s.json' % mode)); bad = [x for x in L if isinstance(x, str)]; L = [x for x in L if not isinstance(x, str)]
print('frames', len(L), 'errors', bad[:2]); jumps = []; last = None
for a, b in zip(L, L[1:]):
    dt = b[0] - a[0]
    if dt <= 0: continue
    if b[6] != last: print('%.1f %s %s layers %d' % (b[0], b[5][:8], b[6], b[7])); last = b[6]
    mv = math.dist(a[1:4], b[1:4]); dy = abs((b[4] - a[4] + 180) % 360 - 180); hand = max(math.dist(p, q) for p, q in zip(a[8], b[8]))
    if (dt < .06 and (hand > 14 or dy > 9)) or mv > 45: jumps.append((round(b[0], 2), 'dt%.3f' % dt, 'move%.0f' % mv, 'turn%.0f' % dy, 'limb%.0f' % hand, b[6]))
print('JUMPS', len(jumps), jumps[:14])

C = json.load(open('shots/cam.json'))
if mode in ('move', 'dream'):
    nxt = 0; big = []
    for a, b in zip(C, C[1:]):
        dt = b[0] - a[0]
        if b[0] >= nxt: print('%.1f speed %d eye %.1f roll %.2f' % (b[0], b[3], b[1][2] - b[4][2], b[2])); nxt = b[0] + (.4 if mode == 'move' else 2)
        if 0 < dt < .06 and (math.dist(a[1], b[1]) / dt > 1100 or abs(a[2] - b[2]) > 1.5): big.append((round(b[0], 2), round(math.dist(a[1], b[1])), round(b[2] - a[2], 1)))
    print('CAMERA JUMPS', len(big), big[:12])

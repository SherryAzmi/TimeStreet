"""The walk to work after each try's save: 1 balloon -> presses button, walks too early; 2 button -> on the phone, walks out;
3 talk -> phone falls, bends down. Shots in shots/dr_s*.png. Usage: story_test.py 123"""
import sys, time, glob, os, shutil, drv
src = open('dream_test.py', encoding='utf8').read()
exec(src[:src.index("for f in glob.glob(OUT")].replace('import time, os, glob, shutil, drv', ''))
STATE = """sd = one(unreal.TSScenarioDirector); ctrl = one(unreal.TSTrafficController); f = sd.father
print('t=%.1f' % gm.get_elapsed(), str(gm.get_round_state()).split('.')[-1], 'step', sd.get_walk_step(), 'hit', sd.was_father_hit(),
      str(f.get_char_state()).split('.')[-1], [round(v) for v in (f.get_actor_location().x, f.get_actor_location().y, f.get_actor_location().z)],
      'light', str(ctrl.get_state()).split('.')[-1], '| banner:', str(sd.get_banner()).replace(chr(10), ' / '), '| say:', str(sd.get_talk_text()).replace(chr(10), ' / '),
      '| msg:', str(gm.get_center_message()).replace(chr(10), ' / '))"""
LOOK = """p = pc.get_controlled_pawn(); p.set_actor_location(unreal.Vector(-10100, 1650, 100), False, True)
pc.set_control_rotation(unreal.Rotator(pitch=-6, yaw=-135, roll=0)); print('view', p.get_actor_location(), pc.get_control_rotation())"""
def wait(s):
    end = now() + s
    while 0 <= now() < end: time.sleep(0.2)
def begin(attempts):
    ed("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()")
    for i in range(40):
        time.sleep(0.5)
        if now() >= 0: break
    time.sleep(3)
    ev("""gi = GS.get_game_instance(w); gi.reset_progress(); gi.set_editor_property('attempts_used', %d); gm.start_round()
p = pc.get_controlled_pawn(); p.set_actor_location(unreal.Vector(-10150, 1250, 100), False, True)
pc.set_control_rotation(unreal.Rotator(pitch=-8, yaw=-150, roll=0))""" % attempts)
def end():
    ev("GS.get_game_instance(w).reset_progress()")
    ed("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()")
    time.sleep(6)
def follow(tag, seconds, shots_at=()):
    """print the state every second; take a shot at the given walk steps (first time each is seen) and at the hit"""
    seen = set(); t_end = now() + seconds
    while 0 <= now() < t_end:
        r = ev(STATE) or ''
        for st in shots_at:
            if (' step %d ' % st) in r and st not in seen:
                seen.add(st); shot('%s_step%d' % (tag, st))
        if 'hit True' in r and 'hit' not in seen:
            seen.add('hit'); time.sleep(0.4); shot(tag + '_hit')
        if 'FAILED' in r.upper() and 'hit' in seen: break
        time.sleep(0.6)
which = sys.argv[1] if len(sys.argv) > 1 else '123'
if '1' in which:
    begin(0); wait(2)
    ev("one(unreal.TSBalloon).interact(pc.get_controlled_pawn())")
    wait(1); ev(LOOK + "\none(unreal.TSBalloon).set_actor_hidden_in_game(True)"); shot('s1_saved')
    follow('s1', 30, (1, 2, 4, 5, 6))
    end()
if '2' in which:
    begin(1); wait(2); ev(LOOK); shot('s2_phone')
    ev("b = [a for a in GS.get_all_actors_of_class(w, unreal.TSCrosswalkButton) if a.get_actor_label().endswith('_E')][0]; b.interact(pc.get_controlled_pawn())")
    wait(1.5); shot('s2_cut_a'); wait(2.2); shot('s2_cut_b')
    follow('s2', 30, (4, 5, 6))
    end()
if '3' in which:
    begin(2); wait(1)
    ev("""sd = one(unreal.TSScenarioDirector); p = pc.get_controlled_pawn()
p.set_actor_location(sd.father.get_actor_location() + unreal.Vector(-170, 120, 0), False, True)
sd.father.interact(p)""")
    wait(0.5); shot('s3_talk')
    for i in range(3):
        wait(1); ev("one(unreal.TSScenarioDirector).choose_talk(0)"); wait(2.8)
    ev(LOOK)
    follow('s3', 35, (1, 2, 3, 5, 6))
    wait(9); shot('s3_ending'); end()
if '4' in which:
    # close looks: the phone at his ear, then the phone on the road as he bends down
    begin(1); wait(1.5)
    ev("p = pc.get_controlled_pawn(); p.set_actor_location(unreal.Vector(-10290, 700, 100), False, True); pc.set_control_rotation(unreal.Rotator(pitch=-5, yaw=160, roll=0))")
    wait(0.5); shot('s4_phone_close')
    end()
    begin(2); wait(1)
    ev("""sd = one(unreal.TSScenarioDirector); p = pc.get_controlled_pawn()
p.set_actor_location(sd.father.get_actor_location() + unreal.Vector(-170, 120, 0), False, True)
sd.father.interact(p)""")
    for i in range(3):
        wait(1); ev("one(unreal.TSScenarioDirector).choose_talk(0)"); wait(2.8)
    ev("p = pc.get_controlled_pawn(); p.set_actor_location(unreal.Vector(-10900, 1150, 100), False, True); pc.set_control_rotation(unreal.Rotator(pitch=-12, yaw=-125, roll=0))")
    seen = 0
    for i in range(80):
        r = ev(STATE) or ''
        if ' step 6 ' in r:
            for k in range(4): shot('s4_drop%d' % k); time.sleep(0.5)
            break
        time.sleep(0.4)
    end()

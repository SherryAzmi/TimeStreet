import time, os, glob, shutil, drv
OUT = r'C:\ohq\unreal\Shahrat\Tools\shots'
SS = r'C:\ohq\unreal\Shahrat\Saved\Screenshots\WindowsEditor'
H = """import unreal
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world()
GS = unreal.GameplayStatics
gm = GS.get_game_mode(w)
pc = GS.get_player_controller(w, 0)
def one(c): return GS.get_all_actors_of_class(w, c)[0]
"""
def ev(code):
    r = drv.run(H + code)
    if r: print('   ', r[:500])
    return r
def ed(code): return drv.run('import unreal\n' + code)
def now():
    r = drv.run(H + "print('%.2f' % GS.get_time_seconds(w))").split()
    try: return float(r[0])
    except Exception: return -1.0
def shot(name):
    before = set(glob.glob(SS + r'\*.png'))
    ev("unreal.SystemLibrary.execute_console_command(w, 'Shot showui')")
    for i in range(30):
        time.sleep(0.35)
        new = set(glob.glob(SS + r'\*.png')) - before
        if new:
            time.sleep(0.9); shutil.copy(sorted(new)[-1], os.path.join(OUT, 'dr_%s.png' % name)); return True
    print('  NO SHOT', name); return False
def at(t, name, extra=None):
    while True:
        n = now()
        if n >= t or n < 0 and t > 0: break
        time.sleep(0.15)
    if extra: ev(extra)
    ok = shot(name)
    print('  %s at world %.1f %s' % (name, now(), 'ok' if ok else 'FAILED'))

for f in glob.glob(OUT + r'\dr_*.png'): os.remove(f)
ed("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()")
for i in range(40):
    time.sleep(0.5)
    if now() >= 0: break
ev("gi=GS.get_game_instance(w); gi.reset_progress()")
t0 = now()
print('PIE world time at start', t0)
at(t0 + 2.6, '1_intro_card')
at(t0 + 8.4, '2_wide')
at(t0 + 13.0, '3_balloon')
at(t0 + 14.6, '4_father_runs')
at(t0 + 15.6, '4b_reach')
at(t0 + 16.4, '5_green_light', "unreal.SystemLibrary.execute_console_command(w, 'stat soundwaves')")
at(t0 + 19.0, '6_car_comes')
at(t0 + 20.5, '7_hit', "unreal.SystemLibrary.execute_console_command(w, 'stat soundwaves')")
ev("print('car', one(unreal.TSStoryCar).get_speed(), 'father', str(one(unreal.TSScenarioDirector).father.get_char_state()))")
at(t0 + 26.0, '8_wake_card_a')
at(t0 + 33.0, '9_wake_card_b')
for i in range(60):
    time.sleep(0.5)
    if 'RUNNING' in drv.run(H + "print(str(gm.get_round_state()))"): break
time.sleep(2.0)
ev("""sd = one(unreal.TSScenarioDirector); car = one(unreal.TSStoryCar); bal = one(unreal.TSBalloon); ctrl = one(unreal.TSTrafficController)
f = sd.father
print('round state', str(gm.get_round_state()), 'elapsed %.1f' % gm.get_elapsed())
print('father', str(f.get_char_state()), f.get_actor_location(), 'phase', str(sd.get_phase()), 'hit', sd.was_father_hit())
print('balloon', str(bal.get_balloon_state()), bal.get_actor_location())
print('car dist %.0f speed %.0f' % (car.get_distance(), car.get_speed()), 'light', str(ctrl.get_state()), '%.1f' % ctrl.get_time_left_in_state())""")
at(now() + 1.0, '10_round_start')
ed("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()")

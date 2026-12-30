import time, os, glob, shutil, drv
OUT = r'C:\ohq\unreal\Shahrat\Tools\shots'
SS = r'C:\ohq\unreal\Shahrat\Saved\Screenshots\WindowsEditor'
H = """import unreal
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_game_world()
GS = unreal.GameplayStatics
gm = GS.get_game_mode(w)
pc = GS.get_player_controller(w, 0)
hud = pc.get_hud()
gi = GS.get_game_instance(w)
def menu():
    return unreal.WidgetLibrary.get_all_widgets_of_class(w, unreal.TSMenuWidget, True)[-1]
"""
def ev(code):
    r = drv.run(H + code)
    if 'ERR' in r or r: print('   ', r[:300])
    return r
def ed(code):
    return drv.run('import unreal\n' + code)
def shot(name):
    before = set(glob.glob(SS + r'\*.png'))
    ev("unreal.SystemLibrary.execute_console_command(w, 'Shot showui')")
    for i in range(30):
        time.sleep(0.4)
        new = set(glob.glob(SS + r'\*.png')) - before
        if new:
            time.sleep(1.0)
            shutil.copy(sorted(new)[-1], os.path.join(OUT, 'ui_%s.png' % name))
            print('  shot', name); return
    print('  NO SHOT', name)
def play():
    ed("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()")
def stop():
    ed("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()"); time.sleep(5)
def state(tag):
    ev("print('%s', str(gm.get_round_state()).split('.')[-1].split(':')[0], 'elapsed %%.1f' %% gm.get_elapsed(), 'attempts', gi.attempts_used, 'paused', GS.is_game_paused(w), 'page', str(menu().get_page()).split('.')[-1].split(':')[0])" % tag)

for f in glob.glob(OUT + r'\ui_*.png'): os.remove(f)
print(ed("s=unreal.GameUserSettings.get_game_user_settings(); print('graphics before', s.get_overall_scalability_level())"))

play(); time.sleep(3)
ev("gi.reset_progress()")
time.sleep(5); shot('1_dream')
time.sleep(18); state('after wake:')
shot('2_hud')
ev("hud.set_paused(True)"); time.sleep(1.5); state('pause:'); shot('3_pause')
t0 = ev("print('t %.2f' % gm.get_elapsed())"); time.sleep(3)
ev("print('after 3s paused t %.2f' % gm.get_elapsed())")
ev("menu().on_settings()"); time.sleep(1)
ev("m=menu(); m.on_master_volume(0.6); m.on_music_volume(0.3); m.on_effects_volume(0.9); m.on_sensitivity(0.5); m.on_subtitles()")
time.sleep(1); shot('4_settings')
ev("print('values', round(gi.master_volume,2), round(gi.music_volume,2), round(gi.effects_volume,2), round(gi.mouse_sensitivity,2), gi.subtitles)")
ev("menu().on_back()"); time.sleep(0.5); state('back:')
ev("menu().on_resume()"); time.sleep(2); state('resume:')
# restart attempt: costs one attempt, reloads, hint appears
ev("hud.set_paused(True)"); time.sleep(1); ev("menu().on_restart_attempt()"); time.sleep(1.5); state('restart:'); shot('5_failmsg')
time.sleep(8); state('reloaded:'); shot('6_dream_hint_nosubs')
print('saved settings survived reload:')
ev("print('values', round(gi.master_volume,2), round(gi.music_volume,2), round(gi.effects_volume,2), round(gi.mouse_sensitivity,2), gi.subtitles)")
ev("gi.set_editor_property('subtitles', True)")
ev("[a.destroy_actor() for a in GS.get_all_actors_of_class(w, unreal.TSDreamDirector)]")
time.sleep(1); ev("gm.start_round()"); time.sleep(1.5); shot('7_hint_panel')
time.sleep(8); shot('8_hint_small')
ev("gm.set_editor_property('round_seconds', 24.0); gm.start_round()"); time.sleep(3); shot('9_low_time')
ev("gm.win_round(True)"); time.sleep(15); state('ending:'); shot('10_ending')
ev("menu().on_main_menu()"); time.sleep(6)
ev("print('level now', GS.get_current_level_name(w, True))")
shot('11_menu_from_ending')
ev("menu().on_settings()"); time.sleep(1); shot('12_menu_settings')
ev("menu().on_back()"); time.sleep(1)
ev("menu().on_new_game()"); time.sleep(7)
ev("print('level now', GS.get_current_level_name(w, True), 'attempts', gi.attempts_used)")
# put the defaults back
ev("gi.set_editor_property('master_volume', 1.0); gi.set_editor_property('music_volume', 0.8); gi.set_editor_property('effects_volume', 1.0); gi.set_editor_property('mouse_sensitivity', 1.0); gi.set_editor_property('subtitles', True); gi.reset_progress()")
stop()

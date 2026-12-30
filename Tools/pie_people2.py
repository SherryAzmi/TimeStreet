import json
src = open('pie_people.py').read()
a = src.index("views = json.load")
src = src[:a] + """views = json.load(open('pie_views.json'))
ed("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()")
time.sleep(4)
ev("gi=GS.get_game_instance(w); gi.reset_progress()")
for i in range(60):
    time.sleep(1.5)
    if 'RUNNING' in drv.run(H + "print(str(gm.get_round_state()))"): break
ev("gm.set_editor_property('round_seconds', 3000.0)")
for name, (frm, to) in views.items():
    look(frm, to); time.sleep(1.2); shot(name)
ed("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()")
"""
exec(compile(src, 'pie_people2', 'exec'))

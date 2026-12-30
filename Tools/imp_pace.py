exec(open('C:/ohq/unreal/Shahrat/Tools/imp_voice.py').read())
ts = []
for n in ('SW_KidLaugh1', 'SW_DadLaugh'):
    t = unreal.AssetImportTask()
    t.filename = 'C:/ohq/unreal/Shahrat/ImportFiles/Audio/%s.wav' % n; t.destination_path = '/Game/TimeGame/Audio/Sounds'
    t.automated = True; t.save = True; t.replace_existing = True; ts.append(t)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(ts)
fx = unreal.load_asset('/Game/TimeGame/Audio/SC_Effects')
for n in ('SW_KidLaugh1', 'SW_DadLaugh'):
    w = unreal.load_asset('/Game/TimeGame/Audio/Sounds/' + n); w.set_editor_property('sound_class_object', fx); unreal.EditorAssetLibrary.save_loaded_asset(w, False)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level('/Game/Street/Street_Main')
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if isinstance(a, unreal.TSDreamDirector):
        a.set_editor_property('intro_seconds', 8.0); a.set_editor_property('wake_seconds', 16.0); a.set_editor_property('black_delay_after_hit', 2.5)
        print('shots', [(str(s.caption), s.duration) for s in a.get_editor_property('shots')])
print('saved level', les.save_current_level())

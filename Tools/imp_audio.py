import unreal, os
AT = unreal.AssetToolsHelpers.get_asset_tools()
src = 'C:/ohq/unreal/Shahrat/ImportFiles/Audio'
tasks = []
for f in sorted(os.listdir(src)):
    if f.endswith('.wav'):
        t = unreal.AssetImportTask()
        t.set_editor_property('filename', src + '/' + f)
        t.set_editor_property('destination_path', '/Game/TimeGame/Audio/Sounds')
        t.set_editor_property('automated', True); t.set_editor_property('save', True); t.set_editor_property('replace_existing', True)
        tasks.append(t)
AT.import_asset_tasks(tasks)
music = unreal.load_asset('/Game/TimeGame/Audio/SC_Music'); fx = unreal.load_asset('/Game/TimeGame/Audio/SC_Effects')
loops = ('SW_AmbStreet', 'SW_CarEngine', 'SW_MusicDream', 'SW_MusicClean', 'SW_MusicCost', 'SW_MusicMorning', 'SW_MusicMemory', 'SW_MusicSad', 'SW_Heartbeat')
for f in sorted(os.listdir(src)):
    n = f[:-4]
    w = unreal.load_asset('/Game/TimeGame/Audio/Sounds/' + n)
    if not w: print('MISSING', n); continue
    w.set_editor_property('looping', n in loops)
    w.set_editor_property('sound_class_object', music if n.startswith('SW_Music') else fx)
    unreal.EditorAssetLibrary.save_loaded_asset(w)
    print(n, 'dur %.2f' % w.get_editor_property('duration'), 'loop', w.get_editor_property('looping'), w.get_editor_property('sound_class_object').get_name())

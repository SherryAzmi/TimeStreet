import unreal, os
src = 'C:/ohq/unreal/Shahrat/ImportFiles/Voice'
tasks = []
for f in sorted(os.listdir(src)):
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', src + '/' + f); t.set_editor_property('destination_path', '/Game/TimeGame/Audio/Voice')
    t.set_editor_property('automated', True); t.set_editor_property('save', True); t.set_editor_property('replace_existing', True)
    tasks.append(t)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
fx = unreal.load_asset('/Game/TimeGame/Audio/SC_Effects'); n = 0
for f in sorted(os.listdir(src)):
    w = unreal.load_asset('/Game/TimeGame/Audio/Voice/' + f[:-4])
    if w:
        w.set_editor_property('sound_class_object', fx); n += unreal.EditorAssetLibrary.save_loaded_asset(w, False)
print('voice clips imported', n, 'of', len(tasks))
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if isinstance(a, unreal.TSDreamDirector):
        a.set_editor_property('wake_seconds', 12.0); print('wake card 12 s')

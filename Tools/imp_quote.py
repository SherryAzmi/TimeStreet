import unreal, hashlib
fx = unreal.load_asset('/Game/TimeGame/Audio/SC_Effects'); tasks = []; names = []
for line in ('He is gone,', 'but every walk beside him is still yours.'):
    n = 'V_' + hashlib.md5(('N|' + line).encode('utf-8')).hexdigest()[:12]; names.append(n)
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', 'C:/ohq/unreal/Shahrat/ImportFiles/Voice/%s.wav' % n); t.set_editor_property('destination_path', '/Game/TimeGame/Audio/Voice')
    t.set_editor_property('automated', True); t.set_editor_property('save', True); t.set_editor_property('replace_existing', True); tasks.append(t)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
for n in names:
    w = unreal.load_asset('/Game/TimeGame/Audio/Voice/' + n); w.set_editor_property('sound_class_object', fx); print(n, unreal.EditorAssetLibrary.save_loaded_asset(w, False))

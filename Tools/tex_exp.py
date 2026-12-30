import unreal, os
out = 'C:/ohq/unreal/Shahrat/Tools/shots/tex'
os.makedirs(out, exist_ok=True)
ar = unreal.AssetRegistryHelpers.get_asset_registry()
n = 0
for a in ar.get_assets_by_path('/Game/Street/People', True):
    if str(a.asset_class_path.asset_name) == 'Texture2D':
        t = a.get_asset()
        task = unreal.AssetExportTask()
        task.set_editor_property('object', t)
        task.set_editor_property('filename', out + '/' + str(a.asset_name) + '.png')
        task.set_editor_property('automated', True)
        task.set_editor_property('prompt', False)
        task.set_editor_property('replace_identical', True)
        unreal.Exporter.run_asset_export_task(task)
        print(a.asset_name, t.blueprint_get_size_x(), t.blueprint_get_size_y(), 'srgb', t.get_editor_property('srgb'), t.get_editor_property('compression_settings'))
        n += 1
print(n)

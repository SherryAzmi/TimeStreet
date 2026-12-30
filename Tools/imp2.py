import unreal
t = unreal.AssetImportTask()
t.set_editor_property('filename', 'C:/ohq/unreal/Shahrat/ImportFiles/Workers.glb')
t.set_editor_property('destination_path', '/Game/Street/People')
t.set_editor_property('automated', True)
t.set_editor_property('save', True)
t.set_editor_property('replace_existing', True)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
ar = unreal.AssetRegistryHelpers.get_asset_registry()
for a in ar.get_assets_by_path('/Game/Street/People', True):
    if str(a.asset_class_path.asset_name) == 'StaticMesh':
        m = a.get_asset(); b = m.get_bounds()
        print(a.package_name, [round(v*2) for v in (b.box_extent.x, b.box_extent.y, b.box_extent.z)], [round(v) for v in (b.origin.x, b.origin.y, b.origin.z)], 'mats', len(m.static_materials))

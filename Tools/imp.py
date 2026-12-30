import unreal
for f, dest in [('SM_Beech.glb', '/Game/Street/Trees'), ('RoadPieces.glb', '/Game/Street/RoadPack')]:
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', 'C:/ohq/unreal/Shahrat/ImportFiles/' + f)
    t.set_editor_property('destination_path', dest)
    t.set_editor_property('automated', True)
    t.set_editor_property('save', True)
    t.set_editor_property('replace_existing', True)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    print('imported', f)

import unreal
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EAL = unreal.EditorAssetLibrary
ar = unreal.AssetRegistryHelpers.get_asset_registry()
for a in ar.get_assets_by_path('/Game/Street/People', True):
    if str(a.asset_class_path.asset_name) == 'Texture2D':
        t = a.get_asset(); t.set_editor_property('max_texture_size', 2048); EAL.save_loaded_asset(t)
n = 0
for a in EAS.get_all_level_actors():
    if isinstance(a, unreal.TSStoryCharacter):
        ph = a.get_editor_property('placeholder')
        sm = ph.static_mesh
        if sm and sm.get_name().startswith('SM_Worker'):
            for i in range(len(sm.static_materials)):
                ph.set_material(i, None)
            a.set_editor_property('placeholder_material', None)
            n += 1
print('cleared overrides on', n, 'people')
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()

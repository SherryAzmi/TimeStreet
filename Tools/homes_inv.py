import unreal
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
print('MAP', w.get_path_name())
print('DIRTY', [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()], [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
ar = unreal.AssetRegistryHelpers.get_asset_registry()
print('FBXPATHS', [p for p in ar.get_all_cached_paths() if 'fbx' in str(p).lower() or 'build' in str(p).lower()])
for a in EAS.get_all_level_actors():
    f = str(a.get_folder_path())
    if 'Build' in f or 'House' in f or 'Build' in a.get_class().get_name():
        o, e = a.get_actor_bounds(False)
        m = ''
        if isinstance(a, unreal.StaticMeshActor):
            sm = a.static_mesh_component.static_mesh; m = sm.get_name() if sm else '-'
        print(a.get_actor_label(), '|', a.get_class().get_name(), f, m, 'c', [round(v) for v in o.to_tuple()], 'e', [round(v) for v in e.to_tuple()], 'yaw', round(a.get_actor_rotation().yaw))

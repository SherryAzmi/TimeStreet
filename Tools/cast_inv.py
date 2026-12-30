import unreal
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in EAS.get_all_level_actors():
    if isinstance(a, unreal.TSStoryCharacter) or 'Boy' in a.get_actor_label() or isinstance(a, unreal.Character):
        s = [c for c in a.get_components_by_class(unreal.SkeletalMeshComponent)]
        L = a.get_actor_location()
        print(a.get_actor_label(), a.get_class().get_name(), [str(t) for t in a.tags], [round(v) for v in L.to_tuple()], round(a.get_actor_rotation().yaw))
        for c in s:
            m = c.get_editor_property('skeletal_mesh_asset')
            if m: print('    ', m.get_path_name(), [x.get_path_name().split('.')[-1] if x else None for x in c.get_materials()])
ar = unreal.AssetRegistryHelpers.get_asset_registry()
for d in ar.get_assets_by_class(unreal.TopLevelAssetPath('/Script/Engine', 'SkeletalMesh')):
    print('SK', d.package_name)

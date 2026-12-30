import unreal
EAL = unreal.EditorAssetLibrary
ar = unreal.AssetRegistryHelpers.get_asset_registry()
sm = [a for a in ar.get_assets_by_path('/Game/Fab/Cartoon_Asian_Boy', True) if str(a.asset_class_path.asset_name) == 'SkeletalMesh']
for a in sm:
    path = str(a.package_name)
    print(path, 'exists-as-asset', EAL.does_asset_exist(path))
    obj = a.get_asset()
    print(' outer pkg', obj.get_outermost().get_name(), 'saved ->', EAL.save_loaded_asset(obj, False))
print(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir()))

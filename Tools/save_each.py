import unreal
EAL = unreal.EditorAssetLibrary
ar = unreal.AssetRegistryHelpers.get_asset_registry()
n = bad = 0
for d in ['/Game/Fab/Cartoon_Asian_Boy', '/Game/Fab/Collection_of_office_workers_x_10']:
    for a in ar.get_assets_by_path(d, True):
        obj = a.get_asset()
        if obj is None: bad += 1; continue
        if EAL.save_loaded_asset(obj, False): n += 1
        else: bad += 1; print('FAILED', a.package_name)
print('saved', n, 'failed', bad)

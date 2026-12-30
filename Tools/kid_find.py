import unreal
AR = unreal.AssetRegistryHelpers.get_asset_registry(); AR.search_all_assets(True)
seen = {}
for cls in ('SkeletalMesh', 'Skeleton', 'AnimSequence', 'Texture2D', 'MaterialInstanceConstant', 'Material', 'World', 'Blueprint'):
    for a in AR.get_assets_by_class(unreal.TopLevelAssetPath('/Script/Engine', cls), False) or []:
        p = str(a.package_name)
        if p.startswith('/Game') and not p.startswith(('/Game/TimeGame', '/Game/Buildings04', '/Game/Characters', '/Game/Street', '/Game/TrafficSign', '/Game/FirstPerson', '/Game/Fab/Megascans')): seen.setdefault(cls, []).append(p)
for k, v in seen.items(): print(k, len(v)); [print('   ', x) for x in v[:70]]

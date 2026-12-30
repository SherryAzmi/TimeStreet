import unreal
ar = unreal.AssetRegistryHelpers.get_asset_registry()
for who in ('Father', 'Passerby', 'Crowd_1'):
    m = unreal.load_asset('/Game/TimeGame/Characters/Mixamo/%s/%s' % (who, who))
    pa = m.get_editor_property('physics_asset')
    print(who, 'physics asset:', pa.get_name() if pa else None)
    items = [str(a.asset_name) + ':' + str(a.asset_class_path.asset_name) for a in ar.get_assets_by_path('/Game/TimeGame/Characters/Mixamo/' + who, True) if str(a.asset_class_path.asset_name) in ('PhysicsAsset', 'Skeleton', 'SkeletalMesh')]
    print('   ', items)

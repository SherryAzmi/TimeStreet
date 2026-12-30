import unreal
ar = unreal.AssetRegistryHelpers.get_asset_registry()
for d in ['/Game/Street/Trees', '/Game/Street/RoadPack']:
    for a in ar.get_assets_by_path(d, True):
        if str(a.asset_class_path.asset_name) == 'StaticMesh':
            m = a.get_asset(); b = m.get_bounds()
            print(a.package_name, [round(v*2) for v in (b.box_extent.x,b.box_extent.y,b.box_extent.z)], [round(v) for v in (b.origin.x,b.origin.y,b.origin.z)], m.get_num_triangles(0), [str(s.material_interface.get_name()) for s in m.static_materials])

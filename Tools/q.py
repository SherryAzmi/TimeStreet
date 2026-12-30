import unreal
ar = unreal.AssetRegistryHelpers.get_asset_registry()
for d in ['/Game/Fab/Grass_Strip_along_road_with_rolled_curb','/Game/Fab/Realistic_Beech_Tree_3D_Vegetation','/Game/Fab/Megascans','/Game/Fab/Modular_City_Road_Pack_–_Game_Ready']:
    for a in ar.get_assets_by_path(d, True):
        cls = str(a.asset_class_path.asset_name)
        if cls in ('StaticMesh',):
            m = a.get_asset(); b = m.get_bounds()
            print(a.package_name, 'ext', [round(v) for v in (b.box_extent.x,b.box_extent.y,b.box_extent.z)], 'org', [round(v) for v in (b.origin.x,b.origin.y,b.origin.z)], 'tris', m.get_num_triangles(0), 'slots', len(m.static_materials))
        elif cls.startswith('Material'):
            print(a.package_name, cls)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
print('world', w.get_name())

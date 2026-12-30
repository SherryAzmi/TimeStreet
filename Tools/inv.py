import unreal, os
ar = unreal.AssetRegistryHelpers.get_asset_registry()
ar.scan_paths_synchronous(['/Game/Fab'], True)
print('pid', os.getpid(), 'world', unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name())
for d in ['/Game/Fab/Cartoon_Asian_Boy', '/Game/Fab/Collection_of_office_workers_x_10']:
    cnt = {}
    for a in ar.get_assets_by_path(d, True):
        k = str(a.asset_class_path.asset_name); cnt[k] = cnt.get(k, 0) + 1
    print(d, cnt)
sm = [a for a in ar.get_assets_by_path('/Game/Fab/Cartoon_Asian_Boy', True) if str(a.asset_class_path.asset_name) in ('SkeletalMesh', 'AnimSequence', 'Skeleton', 'PhysicsAsset')]
for a in sm: print('  ', a.package_name, a.asset_class_path.asset_name)
m = unreal.load_asset('/Game/Fab/Cartoon_Asian_Boy/Asian_Boy/SkeletalMeshes/Asian_Boy')
b = m.get_bounds()
print('boy bounds ext', [round(v) for v in (b.box_extent.x, b.box_extent.y, b.box_extent.z)], 'origin', [round(v) for v in (b.origin.x, b.origin.y, b.origin.z)])
sk = m.get_editor_property('skeleton')
print('skeleton', sk.get_name(), 'bones', sk.get_reference_pose().__len__() if hasattr(sk, 'get_reference_pose') else '?')
print('sockets', [str(s.socket_name) for s in m.get_all_sockets()] if hasattr(m, 'get_all_sockets') else '?')
print('materials', [str(s.material_slot_name) for s in m.materials])

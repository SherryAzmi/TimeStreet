import unreal
ar = unreal.AssetRegistryHelpers.get_asset_registry()
rows = {}
for a in ar.get_assets_by_path('/Game/Characters', True):
    c = str(a.asset_class_path.asset_name)
    if c in ('SkeletalMesh', 'AnimSequence', 'Skeleton', 'AnimMontage', 'BlendSpace', 'IKRigDefinition'):
        rows.setdefault(c, []).append(str(a.package_name).replace('/Game/Characters/Mannequins/', ''))
for c, v in rows.items():
    print(c, len(v))
    if c in ('SkeletalMesh', 'Skeleton'): print('  ', v)
    if c == 'AnimSequence': print('  ', [x for x in v if any(k in x for k in ('Idle', 'Walk', 'Jog', 'Run', 'Fall', 'Death', 'Stand', 'Jump'))][:40])

import unreal
for c in ('GeometryScript_AssetUtils', 'GeometryScriptLibrary_StaticMeshFunctions', 'GeometryScript_StaticMeshFunctions', 'DynamicMesh', 'SkinWeightModifier', 'SkeletonModifier'):
    print(c, hasattr(unreal, c))
for c in dir(unreal):
    if 'GeometryScript' in c and hasattr(getattr(unreal, c), '__dict__'):
        for f in dir(getattr(unreal, c)):
            if 'morph' in f.lower() or 'from_skeletal' in f.lower() or 'to_skeletal' in f.lower(): print(c, f)

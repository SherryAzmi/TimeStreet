import sys; sys.path.insert(0, r'C:\ohq\unreal\Shahrat\Tools')
import importlib, cap; importlib.reload(cap)
import unreal
ar = unreal.AssetRegistryHelpers.get_asset_registry()
acts = []; k = 0
for d in ('/Game/Fab/A_Collection_of_Children_3D_Pack_x_5', '/Game/Fab/Street_props'):
    for p in unreal.EditorAssetLibrary.list_assets(d, recursive=True):
        o = unreal.load_asset(p)
        if isinstance(o, unreal.StaticMesh):
            b = o.get_bounding_box(); print('SM', p, [round(v, 1) for v in b.min.to_tuple()], [round(v, 1) for v in b.max.to_tuple()], 'tris', o.get_num_triangles(0), [m.material_interface.get_name() if m.material_interface else None for m in o.static_materials])
            if 'Children' in p:
                a = cap.EAS.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(-13000, 1300 + 150 * k, 12)); a.static_mesh_component.set_static_mesh(o); k += 1
                h = max(b.max.z - b.min.z, 0.01); s = 120.0 / h; a.set_actor_scale3d(unreal.Vector(s, s, s)); acts.append(a)
        else: print(type(o).__name__, p)
unreal.SystemLibrary.execute_console_command(cap.W, 'r.ShaderCompiler.FinishAllCompilation')
try:
    if k:
        m = 1300 + 75 * (k - 1)
        cap.capture('k_a', (-12500, m, 120), (-13000, m, 70), 85, 1400, 500, bias=3.0)
        cap.capture('k_b', (-13500, m, 120), (-13000, m, 70), 85, 1400, 500, bias=3.0)
finally:
    for a in acts: cap.EAS.destroy_actor(a)

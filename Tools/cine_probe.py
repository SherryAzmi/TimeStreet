import sys; sys.path.insert(0, r'C:\ohq\unreal\Shahrat\Tools')
import importlib, cap; importlib.reload(cap)
import unreal
EAS = cap.EAS
print('DIRTY', [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()], unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor())
for a in EAS.get_all_level_actors():
    if isinstance(a, unreal.TSStoryCharacter):
        p = a.get_editor_property('crossing_path')
        if p:
            s = p.get_component_by_class(unreal.SplineComponent); n = s.get_number_of_spline_points()
            print(a.get_actor_label(), p.get_actor_label(), [[round(v) for v in s.get_location_at_spline_point(i, unreal.SplineCoordinateSpace.WORLD).to_tuple()] for i in range(n)])
    if isinstance(a, unreal.TSDreamDirector):
        for s in a.get_editor_property('shots'): print('SHOT', s.export_text())
    if str(a.get_folder_path()).startswith('House') and not a.get_actor_label().startswith('HomeShell'): print(a.get_actor_label(), a.get_actor_location().to_tuple(), str(a.get_folder_path()))
    if isinstance(a, unreal.PlayerStart): print('START', a.get_actor_location(), a.get_actor_rotation())
D = '/Game/Fab/Living_room_models'
acts = []
i = 0
for p in unreal.EditorAssetLibrary.list_assets(D, recursive=True):
    o = unreal.load_asset(p)
    if isinstance(o, unreal.StaticMesh):
        b = o.get_bounding_box(); print(o.get_name(), [round(v, 1) for v in b.min.to_tuple()], [round(v, 1) for v in b.max.to_tuple()], 'tris', o.get_num_triangles(0), [m.material_interface.get_name() if m.material_interface else None for m in o.static_materials])
    else: print(p, type(o).__name__)
print('MAPS', [str(p) for p in unreal.AssetRegistryHelpers.get_asset_registry().get_all_cached_paths() if str(p).startswith('/Game/Fab/') and str(p).count('/') <= 3])
cap.capture('c_e3', (-10760, 230, 150), (-10560, 230, 100), 70, 500, 500, bias=3.0)
cap.capture('c_w1', (-12620, 650, 150), (-12820, 650, 100), 70, 500, 500, bias=3.0)
cap.capture('c_w3', (-12650, -500, 150), (-12850, -500, 100), 70, 500, 500, bias=3.0)
cap.capture('c_boy', (-10560, 430, 110), (-10430, 430, 80), 60, 500, 500, bias=3.0)
cap.capture('c_dad', (-10590, 760, 160), (-10450, 760, 140), 60, 500, 500, bias=3.0)

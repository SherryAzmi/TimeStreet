import sys; sys.path.insert(0, r'C:\ohq\unreal\Shahrat\Tools')
import importlib, cap; importlib.reload(cap)
cap.capture('before_top', (-11000, 500, 9000), (-10999, 500, 0), 75)
cap.capture('before_cross', (-10300, 2600, 450), (-11300, 300, 50), 75)
V = unreal.Vector if False else None
import unreal
E = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
def temp(path, loc, scale, name):
    a = E.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(*loc)); a.static_mesh_component.set_static_mesh(unreal.load_asset(path)); a.set_actor_scale3d(unreal.Vector(scale,scale,scale)); a.set_actor_label(name); return a
a = temp('/Game/Fab/Modular_City_Road_Pack_\u2013_Game_Ready/modular_road_pack/StaticMeshes/modular_road_pack', (30000, 0, 0), 1.0, 'TMP_road')
cap.capture('pack_road', (28200, -1700, 1500), (30300, 600, 0), 70)
cap.capture('pack_road_top', (30304, 628, 3000), (30305, 628, 0), 70)
E.destroy_actor(a)
b = temp('/Game/Fab/Grass_Strip_along_road_with_rolled_curb/grass_strip_along_road_with_rolled_curb/StaticMeshes/grass_strip_along_road_with_rolled_curb', (30000, 0, 0), 0.01, 'TMP_grass')
cap.capture('pack_grass', (29500, -2500, 500), (30015, -600, 0), 70)
cap.capture('pack_grass_top', (30015, -167, 4000), (30016, -167, 0), 70)
E.destroy_actor(b)
c = temp('/Game/Fab/Megascans/3D/Modular_Sidewalk_Corner_uiswcahdw/Medium/uiswcahdw_tier_2/StaticMeshes/uiswcahdw_tier_2', (30000, 0, 0), 1.0, 'TMP_corner')
cap.capture('pack_corner', (30000-350, -250, 450), (30160, 240, 0), 70)
E.destroy_actor(c)
print('ok')

import sys; sys.path.insert(0, r'C:\ohq\unreal\Shahrat\Tools')
import importlib, cap; importlib.reload(cap)
import unreal
E = cap.EAS
RP = '/Game/Street/RoadPack/RoadPieces/StaticMeshes/'
made = []
def temp(path, loc, scale=(1,1,1)):
    a = E.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(*loc)); a.static_mesh_component.set_static_mesh(unreal.load_asset(path)); a.set_actor_scale3d(unreal.Vector(*scale)); made.append(a); return a
sun_z = 20000
temp(RP+'SM_RoadStraight', (30000, 0, 0)); temp(RP+'SM_RoadCrossing', (30000, 400, 0))
for i, n in enumerate(['SM_StreetLampA','SM_StreetLampB','SM_BusShelter','SM_Railing']):
    temp(RP+n, (31200, -300 + i*220, 0))
cap.capture('prev_roads_top', (30000, 200, 900), (30001, 200, 0), 55, 1280, 960, 4.0)
cap.capture('prev_props', (30750, 50, 260), (31200, 40, 100), 80, 1280, 720, 4.0)
t = temp('/Game/Street/Trees/SM_Beech/StaticMeshes/SM_Beech', (33000, 0, 0))
cap.capture('prev_tree', (31000, -900, 600), (33000, 0, 550), 60, 1280, 960, 4.0)
g = temp('/Game/Fab/Grass_Strip_along_road_with_rolled_curb/grass_strip_along_road_with_rolled_curb/StaticMeshes/grass_strip_along_road_with_rolled_curb', (36000, 0, 0), (0.01,0.01,0.01))
cap.capture('prev_grass_end', (36015, -2600, 80), (36015, -2200, 0), 70, 1280, 720, 4.0)
sm = g.static_mesh_component.static_mesh
b = sm.get_bounds()
W = cap.W
sys_lib = unreal.SystemLibrary
for dx in range(-190, 220, 40):
    x = 36000 + dx
    hit = sys_lib.line_trace_single(W, unreal.Vector(x, -168, 300), unreal.Vector(x, -168, -300), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
    print('x', dx, 'z', round(hit.to_tuple()[4].z, 1) if hit else None)
for a in made: E.destroy_actor(a)

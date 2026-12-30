import sys; sys.path.insert(0, r'C:\ohq\unreal\Shahrat\Tools')
import importlib, cap; importlib.reload(cap)
import unreal
E = cap.EAS
RP = '/Game/Street/RoadPack/RoadPieces/StaticMeshes/'
made = []
def temp(path, loc, scale=(1,1,1)):
    a = E.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(*loc)); a.static_mesh_component.set_static_mesh(unreal.load_asset(path)); a.set_actor_scale3d(unreal.Vector(*scale)); made.append(a); return a
temp(RP+'SM_RoadStraight', (30000, 0, 0)); temp(RP+'SM_RoadCrossing', (30000, 400, 0))
t = temp('/Game/Street/Trees/SM_Beech/StaticMeshes/SM_Beech', (33000, 0, 0))
g = temp('/Game/Fab/Grass_Strip_along_road_with_rolled_curb/grass_strip_along_road_with_rolled_curb/StaticMeshes/grass_strip_along_road_with_rolled_curb', (36000, 0, 0), (0.01,0.01,0.01))
unreal.SystemLibrary.execute_console_command(cap.W, 'r.ShaderCompiler.FinishAllCompilation')
cap.capture('prev_roads_top', (30000, 200, 900), (30001, 200, 0), 55, 1280, 960, 4.0)
cap.capture('prev_tree', (31200, -700, 600), (33000, 0, 600), 60, 960, 960, 4.0)
for yy in (-1800, -600, 600, 1800):
    cap.capture('prev_grass_%d' % (yy+2000), (36015, yy, 1100), (36016, yy, 0), 75, 960, 960, 3.0)
for a in made: E.destroy_actor(a)

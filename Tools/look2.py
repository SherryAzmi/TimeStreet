import sys; sys.path.insert(0, r'C:\ohq\unreal\Shahrat\Tools')
import importlib, cap; importlib.reload(cap)
import unreal
E = cap.EAS
def temp(path, loc, scale):
    a = E.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(*loc)); a.static_mesh_component.set_static_mesh(unreal.load_asset(path)); a.set_actor_scale3d(unreal.Vector(scale,scale,scale)); return a
b = temp('/Game/Fab/Grass_Strip_along_road_with_rolled_curb/grass_strip_along_road_with_rolled_curb/StaticMeshes/grass_strip_along_road_with_rolled_curb', (30000, 0, 0), 0.01)
cap.capture('pack_grass_close', (29750, -400, 220), (30015, -100, 0), 70)
E.destroy_actor(b)
cap.capture('before_cross', (-10300, 2600, 450), (-11300, 300, 50), 75)

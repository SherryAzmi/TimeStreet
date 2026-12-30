import sys; sys.path.insert(0, r'C:\ohq\unreal\Shahrat\Tools')
import unreal, importlib, cap; importlib.reload(cap)
E = cap.EAS
for i in range(1, 11):
    a = E.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(50000, 0, 90))
    a.static_mesh_component.set_static_mesh(unreal.load_asset('/Game/Street/People/Workers/StaticMeshes/SM_Worker_%02d' % i))
    cap.capture('pw_%02d' % i, (50000, -420, 110), (50000, 0, 90), 38, 320, 480, 3.0)
    E.destroy_actor(a)

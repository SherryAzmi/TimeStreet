import sys; sys.path.insert(0, r'C:\ohq\unreal\Shahrat\Tools')
import unreal, importlib, cap; importlib.reload(cap)
m = unreal.load_asset('/Game/Fab/Cartoon_Asian_Boy/Asian_Boy/SkeletalMeshes/Asian_Boy')
sk = m.get_editor_property('skeleton')
print([a for a in dir(sk) if 'bone' in a.lower()][:12])
print([a for a in dir(m) if 'bone' in a.lower() or 'socket' in a.lower() or 'ref' in a.lower()][:20])
names = []
try:
    names = [str(n) for n in unreal.AnimationLibrary.get_bone_names(sk)] if hasattr(unreal.AnimationLibrary, 'get_bone_names') else []
except Exception as e: print('names err', e)
print(len(names), names[:80])
E = cap.EAS
a = E.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(40000, 0, 0), unreal.Rotator(pitch=0, yaw=0, roll=0))
a.skeletal_mesh_component.set_skeletal_mesh_asset(m)
cap.capture('boy_front', (40500, 0, 120), (40000, 0, 110), 40, 640, 720, 3.0)
cap.capture('boy_side', (40000, 500, 120), (40000, 0, 110), 40, 640, 720, 3.0)
cap.capture('boy_back', (39500, 0, 120), (40000, 0, 110), 40, 640, 720, 3.0)
E.destroy_actor(a)

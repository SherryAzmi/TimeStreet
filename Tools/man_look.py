import sys; sys.path.insert(0, r'C:\ohq\unreal\Shahrat\Tools')
import importlib, cap; importlib.reload(cap)
import unreal
for a in cap.EAS.get_all_level_actors():
    if a.get_actor_label().startswith('Passerby'):
        L = a.get_actor_location(); f = a.get_actor_forward_vector()
        cap.capture('man_back', (L.x - f.x*260 + 60, L.y - f.y*260, L.z + 60), (L.x, L.y, L.z + 10), 50, 640, 360, 2.5)
        cap.capture('man_front', (L.x + f.x*260, L.y + f.y*260, L.z + 60), (L.x, L.y, L.z + 10), 50, 640, 360, 2.5)

import unreal
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
import sys; sys.path.insert(0, r'C:\ohq\unreal\Shahrat\Tools')
import cap
sd = [a for a in EAS.get_all_level_actors() if isinstance(a, unreal.TSScenarioDirector)][0]; L = sd.father.get_actor_location()
for i, (x, y) in enumerate(((110, -40), (110, 40), (60, -150), (-60, 150))): cap.capture('dad_%d' % i, (L.x + x, L.y + y, L.z + 75), (L.x, L.y, L.z + 45), 45, 640, 360, 3.0)
